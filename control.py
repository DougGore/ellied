# Home Assistant control over MQTT. Optional: ellied.py only uses it when the
# device config has MQTT_HOST (the tree does, the Pico doesn't).
#
# MQTT runs in a background thread. Messages from Home Assistant just change
# the values on Control, and the main loop reads them each frame.
#
# Home Assistant finds everything by itself (MQTT discovery):
#   light    on/off, brightness, and the effect: "Cycle" or one pixlet
#   number   seconds per effect when cycling
#   sensor   Show: the effect playing now
#   sensor   Power: Running, Shutting down, Safe to switch off, or Offline
#   button   Prepare for power off

import json
import os
import threading
import paho.mqtt.client as mqtt

CYCLE = "Cycle"

# Settings from Home Assistant that should survive a power cycle (git ignores it)
SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "saved.json")

class Control:
    def __init__(self, config, secrets, effects, fx_name, fx_time):
        """effects maps each pixlet's FX_NAME to its module name."""
        # What Home Assistant has asked for
        self.on = True
        self.brightness = config.BRIGHTNESS   # 0-255, like Home Assistant
        self.fx_name = fx_name          # pixlet module name, or None to cycle
        self.fx_time = fx_time          # seconds per effect when cycling
        self.load_settings()
        self.effect_changed = False     # set when Home Assistant picks an effect
        self.power_off_requested = False

        self.config = config
        self.secrets = secrets
        self.effects = effects
        self.device_id = "ellied_" + config.DEVICE_ID
        self.topic = "ellied/" + config.DEVICE_ID + "/"
        self.show = ""
        self.shutting_down = False
        self.connected = threading.Event()

        # If the connection drops, the broker tells Home Assistant we're offline
        self.client = self.connect(will="Offline")

    def connect(self, will):
        """Connect in the background, retrying until the broker is there.
        The broker publishes will as our Power state if we disappear."""
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=self.device_id)
        client.username_pw_set(self.secrets.MQTT_USER, self.secrets.MQTT_PASSWORD)
        client.will_set(self.topic + "power", will, retain=True)
        client.on_connect = self.on_connect
        client.on_message = self.on_message
        # A short keepalive, so if we vanish without disconnecting (e.g. the
        # network goes first) the broker notices in about 15s rather than 90
        client.connect_async(self.config.MQTT_HOST, self.config.MQTT_PORT, keepalive=10)
        client.loop_start()
        return client

    def publish(self, subtopic, payload, retain=True):
        self.client.publish(self.topic + subtopic, payload, retain=retain)

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            print("MQTT: couldn't connect ({})".format(reason_code))
            return

        print("MQTT: connected to Home Assistant")
        client.subscribe(self.topic + "light/set")
        client.subscribe(self.topic + "fx_time/set")
        client.subscribe(self.topic + "power_off")
        self.publish_discovery()
        self.publish("power", "Shutting down" if self.shutting_down else "Running")
        self.publish_state()
        self.publish("show", self.show)
        self.connected.set()

    def on_message(self, client, userdata, message):
        subtopic = message.topic[len(self.topic):]
        payload = message.payload.decode()

        if subtopic == "light/set":
            command = json.loads(payload)
            if "state" in command:
                self.on = command["state"] == "ON"
            if "brightness" in command:
                self.brightness = command["brightness"]
                self.save_settings()
            if command.get("effect") == CYCLE:
                self.fx_name = None
                self.effect_changed = True
            elif command.get("effect") in self.effects:
                self.fx_name = self.effects[command["effect"]]
                self.effect_changed = True
            self.publish_state()

        elif subtopic == "fx_time/set":
            self.fx_time = int(float(payload))
            self.save_settings()
            self.publish_state()

        elif subtopic == "power_off":
            self.power_off_requested = True

    def load_settings(self):
        """Brightness and seconds per effect as last set in Home Assistant, so a
        power cycle brings them back. On/off and the effect aren't saved: the
        tree always starts on and cycling."""
        try:
            with open(SETTINGS_FILE) as f:
                saved = json.load(f)
            self.brightness = saved["brightness"]
            self.fx_time = saved["fx_time"]
        except (OSError, ValueError, KeyError):
            pass    # nothing saved yet (or a damaged file): use the defaults

    def save_settings(self):
        # Write a new file and swap it in, so losing power mid-write can't
        # leave a half-written one
        with open(SETTINGS_FILE + ".new", "w") as f:
            json.dump({"brightness": self.brightness, "fx_time": self.fx_time}, f)
        os.replace(SETTINGS_FILE + ".new", SETTINGS_FILE)

    def publish_state(self):
        effect = CYCLE
        for fx_title, module in self.effects.items():
            if module == self.fx_name:
                effect = fx_title

        self.publish("light", json.dumps({
            "state": "ON" if self.on else "OFF",
            "brightness": self.brightness,
            "effect": effect
        }))
        self.publish("fx_time", str(self.fx_time))

    def set_show(self, fx_title):
        """Tell Home Assistant which effect is playing now."""
        self.show = fx_title
        self.publish("show", fx_title)

    def power_off(self):
        """Shut the Pi down cleanly. Home Assistant shows "Safe to switch off" once
        the shutdown has stopped Ellie D and the Pi has left the network, which is
        late in the shutdown but a few seconds before it has completely finished
        (measured 2026-12-06: 5.3s after the button press). Fine for a person
        walking to the plug; an automation should wait about 15s more."""
        print("Shutting down for power off")
        self.shutting_down = True

        # Swap the last will for one that says it's safe: disconnect cleanly (so
        # the "Offline" will isn't sent), then reconnect with the new one. The
        # broker sends it when the shutdown stops us and our connection closes.
        self.client.disconnect()
        self.client.loop_stop()
        self.connected.clear()
        self.client = self.connect(will="Safe to switch off")
        self.connected.wait(10)

        os.system(self.config.POWER_OFF_COMMAND)

    def publish_discovery(self):
        """Describe our entities to Home Assistant, which then creates them."""
        device = {
            "identifiers": [self.device_id],
            "name": self.config.DEVICE_NAME,
            "manufacturer": "Ellie D"
        }

        # Everything but the Power sensor is unavailable unless we're Running
        available = [{
            "topic": self.topic + "power",
            "value_template": "{{ 'online' if value == 'Running' else 'offline' }}"
        }]

        entities = [
            ("light", "light", {
                "name": None,       # just the device name
                "schema": "json",
                "command_topic": self.topic + "light/set",
                "state_topic": self.topic + "light",
                "brightness": True,
                "effect": True,
                "effect_list": [CYCLE] + sorted(self.effects),
                "availability": available
            }),
            ("number", "fx_time", {
                "name": "Seconds per effect",
                "command_topic": self.topic + "fx_time/set",
                "state_topic": self.topic + "fx_time",
                "min": 10, "max": 600, "step": 5,
                "unit_of_measurement": "s",
                "icon": "mdi:timer-outline",
                "availability": available
            }),
            ("sensor", "show", {
                "name": "Show",
                "state_topic": self.topic + "show",
                "icon": "mdi:pine-tree",
                "availability": available
            }),
            ("sensor", "power", {
                "name": "Power",
                "state_topic": self.topic + "power",
                "icon": "mdi:power-plug"
            }),
            ("button", "power_off", {
                "name": "Prepare for power off",
                "command_topic": self.topic + "power_off",
                "icon": "mdi:power",
                "availability": available
            }),
        ]

        for component, key, entity in entities:
            entity["unique_id"] = self.device_id + "_" + key
            entity["device"] = device
            topic = "homeassistant/{}/{}/{}/config".format(component, self.device_id, key)
            self.client.publish(topic, json.dumps(entity), retain=True)

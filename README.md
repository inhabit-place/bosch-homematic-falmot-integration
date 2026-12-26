# Floor Heating Rooms

A Home Assistant integration that regulates HmIP-FALMOT-C12 floor heating channels with Bosch Smart Home thermostats. It adds a **Floor heating** page to the sidebar that shows the actual temperature, set temperature and channel level of every room.

## Requirements

- The **Bosch SHC** integration, with your room thermostats as `climate` entities
- **Homematic(IP) Local for OpenCCU**, with the FALMOT
- FALMOT firmware 1.6 or later. Older firmware only reports the level, so rooms can be shown but not controlled.
- Home Assistant 2026.10 or later (tested with 2026.10.4)

## Install

With HACS:

1. In HACS, open the menu at the top right and choose **Custom repositories**.
2. Paste the URL of this GitHub repository, choose the type **Integration** and add it.
3. Search for **Floor Heating Rooms** in HACS, download it and restart Home Assistant.

Without HACS, copy `custom_components/floor_heating_rooms` into the `custom_components` folder of your Home Assistant configuration and restart.

Then go to **Settings > Devices & services > Add integration**, choose **Floor Heating Rooms**, and open **Floor heating** in the sidebar.

## Test one channel first

Some FALMOT devices drop a level that was set from outside after less than a minute. Check yours before you rely on this:

1. Add one room with one channel and switch it to **Manual**.
2. Set the slider to 50 %.
3. Wait at least 30 minutes. The level must still be 50 %.

If it falls back, turn off hydraulic balancing for the FALMOT in OpenCCU and remove direct links between the channel and Homematic wall thermostats, then test again. If it still falls back, the device does not accept external control and this integration can't change that.

## Set up the rooms

On the **Setup** tab, add rooms one by one or create one per Bosch thermostat. A room is an area of Home Assistant: choose the area, its thermostat and its channels. The room keeps the area's name, also when you rename the area. Each area can have one room. A channel can belong to only one room. Control starts as soon as a room in Auto has a channel.

Each room has a mode:

| Mode | What happens |
| --- | --- |
| Auto | The level follows the thermostat |
| Manual | The level stays at the slider value |
| Monitor | Display only, nothing is sent |

New rooms start in Auto. Rooms with a Homematic thermostat start in Monitor, because that thermostat usually controls the FALMOT directly already. Don't switch such a room to Auto or Manual while the direct link exists, or both will set the level.

## How the level is calculated

    level = 20 % + 100 % for each kelvin below the set temperature

The valve is fully open when the room is 0.8 K or more too cold, 20 % open at the set temperature and closed when the room is 0.2 K too warm. This rule was fitted to recorded data of an installation with HmIP wall thermostats and two HmIP-FALMOT-C12 on firmware 1.6.2, so rooms with other thermostats should behave the same way.

The values can be changed on the **Settings** tab. If rooms settle too warm or too cold, turn on the slow correction, for example with 720 minutes.

- **Thermostat off:** the valve closes. It opens again if the room falls below the frost protection temperature.
- **Thermostat cooling:** the valve closes. Cooling through the floor is not supported.
- **Thermostat unavailable:** the last level is kept for 30 minutes, then the emergency level (15 %) is used.
- **Channel loses its level:** it is sent again after 5 minutes. After three losses in a row the room shows a warning and the integration retries once per hour, to protect the radio duty cycle and the motors. A change at the thermostat is still sent at once.

## Limits

- The valves are only regulated while Home Assistant and OpenCCU are running. Otherwise the FALMOT does whatever its own firmware decides.
- If all valves can be closed at the same time, make sure your pump or heat pump tolerates that, or set a lowest level for some rooms. The lowest level does not apply while a thermostat is off or cooling.
- Deleting a room or removing the integration leaves the valves at their current level.

## Development

`pip install pytest-homeassistant-custom-component` and run `pytest`.

To publish an update, raise `version` in `manifest.json` and create a GitHub release with the same number. HACS then offers it as an update.

# Central Heating Management

A Home Assistant integration that brings the heating of a house onto one page, **Central Heating** in the sidebar:

- **Floors:** every floor with the areas that have a temperature, created automatically
- **Rooms:** regulates HmIP-FALMOT-C12 floor heating channels with Bosch Smart Home thermostats
- **Heat sources:** any number of heat pumps, boilers and others, with heating, hot water, the areas they heat and a heating curve that follows the outdoor temperature

## Requirements

- The **Bosch SHC** integration, with your room thermostats as `climate` entities
- **Homematic(IP) Local for OpenCCU**, with the FALMOT
- FALMOT firmware 1.6 or later. Older firmware only reports the level, so rooms can be shown but not controlled.
- Home Assistant 2026.10 or later (tested with 2026.10.4)

## Install

With HACS:

1. In HACS, open the menu at the top right and choose **Custom repositories**.
2. Paste the URL of this GitHub repository, choose the type **Integration** and add it.
3. Search for **Central Heating Management** in HACS, download it and restart Home Assistant.

Without HACS, copy `custom_components/central_heating_management` into the `custom_components` folder of your Home Assistant configuration and restart.

Then go to **Settings > Devices & services > Add integration**, choose **Central Heating Management**, and open **Central Heating** in the sidebar.

## Update from Floor Heating Rooms (version 0.3 or older)

The integration got a new name and a new internal ID, so Home Assistant sees it as a new one. **Don't delete the old integration first, that deletes your rooms.**

1. Install the new version and restart Home Assistant.
2. Add **Central Heating Management** under **Settings > Devices & services**. It imports your rooms and settings and then waits.
3. Delete the old **Floor Heating Rooms** entry there. The new integration starts by itself within a few minutes.
4. If the folder `custom_components/floor_heating_rooms` still exists, delete it and restart.

The valves are not regulated between steps 2 and 3 if the old version no longer runs.

## Test one channel first

1. Add one room with one channel and switch it to **Manual**.
2. Set the slider to 50 %.
3. Wait at least 30 minutes. The level must still be about 50 %.

If it falls back, remove direct links between the channel and Homematic wall thermostats in OpenCCU and turn off hydraulic balancing, then test again.

## Set up the rooms

On the **Setup** tab, add rooms one by one or create one per Bosch thermostat. A room is an area of Home Assistant: choose the area, its thermostat and its channels. The room keeps the area's name, also when you rename the area. Each area can have one room. A channel can belong to only one room. Control starts as soon as a room in Auto has a channel.

Each room has a mode:

| Mode | What happens |
| --- | --- |
| Auto | The level follows the thermostat |
| Manual | The level stays at the slider value |
| Monitor | Display only, nothing is sent |

New rooms start in Auto. Rooms with a Homematic thermostat start in Monitor, because that thermostat usually controls the FALMOT directly already. Don't switch such a room to Auto or Manual while the direct link exists, or both will set the level.

## Floor views

Every floor that has areas with a temperature gets a view. Areas with a thermostat show a dial to change the set temperature, all areas show the last 24 hours, and humidity, air quality, smoke detectors and valve levels if there are any.

The temperature of an area comes from the first of these that exists: your choice under **Setup > Floor views**, the temperature sensor in the settings of the area, the room set up here, a room sensor in the area, its thermostat. Temperatures of disks, inverters or pipes are not used automatically. A device without an area counts if it is named after one, like "Guest Room thermostat".

## Heat sources

Under **Setup > Heat sources**, add each heat pump, boiler or other device that produces heat. Choose the device and everything else is filled in from it: what controls the heating and the hot water, the actual and set temperatures, the outdoor temperature and further values to show. A gateway includes the devices behind it. Check the proposal and change what does not fit.

- A device that only has sensors, like a gas boiler behind a Bosch K 40 RF gateway, is shown but can't be controlled.
- Tick the areas each source heats. An area belongs to one source.

### Heating curve

Each source whose heating temperature can be set (a climate or number entity) has its own heating curve. Choose a heating temperature and mode for each outdoor temperature range. When the curve is on:

- The heating is set whenever the outdoor temperature changes. A manual change lasts until then.
- If the heating is switched off, the curve does not switch it on.
- Without an outdoor temperature, the last setting stays.

The page lists automations that set the temperature of the same source and can turn them off, so that only one of them decides.

## How the level is calculated

    level = 20 % + 100 % for each kelvin below the set temperature

The valve is fully open when the room is 0.8 K or more too cold, 20 % open at the set temperature and closed when the room is 0.2 K too warm. This rule was fitted to recorded data of an installation with HmIP wall thermostats and two HmIP-FALMOT-C12 on firmware 1.6.2, so rooms with other thermostats should behave the same way.

The values can be changed on the **Settings** tab. If rooms settle too warm or too cold, turn on the slow correction, for example with 720 minutes.

- **Thermostat off:** the valve closes. It opens again if the room falls below the frost protection temperature.
- **Thermostat cooling:** the valve closes. Cooling through the floor is not supported.
- **Thermostat unavailable:** the last level is kept for 30 minutes, then the emergency level (15 %) is used.
- **Refresh:** a FALMOT without a wall thermostat closes the valve about 13 minutes after the last level it received (seen on firmware 1.6.2). The integration therefore sends the level of every open valve again every 5 minutes, changed by 0.5 %, because Homematic(IP) Local does not send unchanged values.
- **Channel does not take over a level:** it is sent again after 2 minutes. After five times in a row the room shows a warning and the level is sent every 10 minutes. A change at the thermostat is still sent at once.

## Limits

- **If Home Assistant or OpenCCU stops, the valves close after about 13 minutes** and stay closed until it runs again. Keep that in mind for frost protection when nobody is home.
- If all valves can be closed at the same time, make sure your pump or heat pump tolerates that, or set a lowest level for some rooms. The lowest level does not apply while a thermostat is off or cooling.
- Deleting a room or removing the integration leaves the valves at their current level.

## Development

`pip install pytest-homeassistant-custom-component` and run `pytest`.

To publish an update, raise `version` in `manifest.json` and create a GitHub release with the same number. HACS then offers it as an update.

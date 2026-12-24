# Flame Boss for Home Assistant

<p align="center">
  <img src="assets/flameboss.svg" alt="Flame Boss" width="280" />
</p>

Home Assistant integration for Flame Boss Smoker Controller Kit.

It connects to the MQTT broker your Flame Boss controllers publish to (local push, no cloud). Each controller becomes a device with a climate entity for the pit temperature and target, sensors for the meat probes and blower duty, and an Online sensor. Controllers can be limited to specific device IDs or auto-discovered from the broker.

<!-- ha-marketplace:exclude-start -->
# Installation

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=theOrakle&repository=flameboss&category=integration)

The button above opens this repository in your Home Assistant. On Home Assistant 2026.10 or older it opens HACS instead, if you have it installed.

## Marketplace (Home Assistant 2026.11 and newer)

Home Assistant 2026.11 replaced HACS with the built-in Marketplace. This integration is not in the Marketplace catalog, so you add it from its GitHub link first.

1. Go to **Settings** → **Marketplace**. The first time, accept the community-content warning (**I understand the risks and agree** → **Continue**).
2. Select **Add from link** in the upper-right corner.
3. Enter `theOrakle/flameboss` under **GitHub link** and select **Add**. If you haven't connected GitHub yet, Home Assistant asks you to connect it first.
4. Open **Flame Boss** and select **Install**.
5. Check the version and select **Install** again.
6. Select **Restart Home Assistant**, then continue with [Configuration](#configuration).

Already installed through HACS? You don't need to do anything. Home Assistant moved it to the Marketplace when you updated to 2026.11, and it keeps receiving updates.

<details>
<summary>HACS (Home Assistant 2026.10 and older)</summary>

1. Open **HACS**.
2. Click the three-dot menu (⋮) in the top right corner and select **Custom repositories**.
3. Enter `https://github.com/theOrakle/flameboss` under _Add custom repository URL_, select **Integration** as the _Type_, and click **Add**.
4. Close the _Custom repositories_ window.
5. Search for **Flame Boss**, open it, and click **Download**.
6. Restart Home Assistant, then continue with [Configuration](#configuration).

</details>

## Manual installation

1. Download or clone this repository.
2. Copy the **custom_components/flameboss** folder into the **custom_components** folder of your Home Assistant configuration directory.
   - An easy way to do this is using the [Samba add-on](https://www.home-assistant.io/getting-started/configuration/#editing-configuration-via-sambawindows-networking), but feel free to do so however you want.
3. Restart Home Assistant, then continue with [Configuration](#configuration).

A manual install doesn't tell you when a new version is out, and you repeat these steps for every update. Installing through the Marketplace gives you an update entity, so new versions show up under **Settings** → **Updates**.
<!-- ha-marketplace:exclude-end -->

# Configuration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=flameboss)

There is a config flow for this integration. After installing the custom component:

1. Go to **Settings** → **Devices & services**
2. Click **+ Add integration** (bottom right) to set up a new integration
3. Search for **Flameboss** and click on it
4. You will be guided through the rest of the setup process via the config flow

If your MQTT broker requires a login, enter the username and password during setup. To add or change them later, or to move to another broker, open the integration under **Settings** → **Devices & services**, click the three-dot menu (⋮) next to the entry and choose **Reconfigure**. TLS connections are not supported.

# Updating

New versions show up under **Settings** → **Updates**. Install the update and restart Home Assistant.

# Actions

This integration does not provide any actions. Control devices through the entities it creates (for example with the standard `switch`, `light`, `select` or `climate` actions).

# Removing the integration

1. Go to **Settings** → **Devices & services**, open **Flame Boss**, click the three-dot menu (⋮) next to the entry and choose **Delete**. The MQTT broker entry, its devices and its entities are removed.
2. Remove the integration's files:
   - **Marketplace:** Home Assistant asks _Also uninstall Flame Boss?_ right after the delete. Select **Uninstall**. If you chose **Keep**, go to **Settings** → **Marketplace**, open **Flame Boss**, click the three-dot menu (⋮) and choose **Uninstall**.
   - **HACS (Home Assistant 2026.10 and older):** open **HACS**, find **Flame Boss**, click the three-dot menu (⋮) and choose **Remove**.
   - **Manual install:** delete the **custom_components/flameboss** folder.
3. Restart Home Assistant.

---

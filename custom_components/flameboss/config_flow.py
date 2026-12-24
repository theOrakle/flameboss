from __future__ import annotations

import logging
import aiomqtt
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers import selector

from .api import async_test_connection
from .const import (
    CONF_DEVICE_IDS,
    CONF_MQTT_HOST,
    CONF_MQTT_PASSWORD,
    CONF_MQTT_PORT,
    CONF_MQTT_USERNAME,
    DEFAULT_MQTT_HOST,
    DEFAULT_MQTT_PORT,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


def _parse_device_ids(raw: str) -> list[int]:
    if not raw:
        return []
    ids: list[int] = []
    for part in raw.split(","):
        part = part.strip()
        if part and part.isdigit():
            ids.append(int(part))
    return sorted(set(ids))


# CONNACK codes for bad or missing credentials (MQTT 3.1.1 and 5).
_AUTH_RETURN_CODES = {4, 5, 134, 135}

_PASSWORD_SELECTOR = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)


async def _async_broker_error(host: str, port: int, username: str, password: str) -> str | None:
    """Try the broker and return a form error key, or None when it works."""
    try:
        await async_test_connection(host, port, username, password)
    except (aiomqtt.MqttError, TimeoutError, OSError) as err:
        _LOGGER.debug("Cannot connect to MQTT broker %s:%s: %s", host, port, err)
        rc = getattr(err, "rc", None)
        if getattr(rc, "value", rc) in _AUTH_RETURN_CODES:
            return "invalid_auth"
        return "cannot_connect"
    return None


class FlameBossConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            host = (user_input.get(CONF_MQTT_HOST) or "").strip()
            port = int(user_input.get(CONF_MQTT_PORT) or DEFAULT_MQTT_PORT)

            if not host:
                errors["base"] = "host_required"
                return self.async_show_form(step_id="user", data_schema=self._schema(user_input), errors=errors)

            username = (user_input.get(CONF_MQTT_USERNAME) or "").strip()
            password = user_input.get(CONF_MQTT_PASSWORD) or ""
            if error := await _async_broker_error(host, port, username, password):
                errors["base"] = error
                return self.async_show_form(step_id="user", data_schema=self._schema(user_input), errors=errors)

            await self.async_set_unique_id(f"{host}:{port}")
            self._abort_if_unique_id_configured()

            data = {
                CONF_MQTT_HOST: host,
                CONF_MQTT_PORT: port,
                CONF_DEVICE_IDS: _parse_device_ids(user_input.get(CONF_DEVICE_IDS, "")),
            }
            if username:
                data[CONF_MQTT_USERNAME] = username
                data[CONF_MQTT_PASSWORD] = password
            return self.async_create_entry(title=f"Flame Boss ({host})", data=data)

        return self.async_show_form(step_id="user", data_schema=self._schema(), errors=errors)

    async def async_step_reconfigure(self, user_input: dict | None = None) -> ConfigFlowResult:
        """Change the broker address or login of an existing entry."""
        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()
        current = entry.data

        if user_input is not None:
            host = (user_input.get(CONF_MQTT_HOST) or "").strip()
            port = int(user_input.get(CONF_MQTT_PORT) or DEFAULT_MQTT_PORT)
            username = (user_input.get(CONF_MQTT_USERNAME) or "").strip()
            password = user_input.get(CONF_MQTT_PASSWORD) or ""
            # A blank password keeps the saved one for the same user.
            if username and not password and username == current.get(CONF_MQTT_USERNAME):
                password = current.get(CONF_MQTT_PASSWORD, "")

            if not host:
                errors["base"] = "host_required"
            elif error := await _async_broker_error(host, port, username, password):
                errors["base"] = error
            else:
                unique_id = f"{host}:{port}"
                if unique_id != entry.unique_id:
                    # Moving to a broker another entry already uses must not merge them.
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=unique_id,
                    title=f"Flame Boss ({host})",
                    data_updates={
                        CONF_MQTT_HOST: host,
                        CONF_MQTT_PORT: port,
                        CONF_MQTT_USERNAME: username,
                        CONF_MQTT_PASSWORD: password if username else "",
                    },
                )

        values = user_input or current
        schema = vol.Schema(
            {
                vol.Required(CONF_MQTT_HOST, default=values.get(CONF_MQTT_HOST, "")): str,
                vol.Required(CONF_MQTT_PORT, default=values.get(CONF_MQTT_PORT, DEFAULT_MQTT_PORT)): int,
                vol.Optional(
                    CONF_MQTT_USERNAME,
                    description={"suggested_value": values.get(CONF_MQTT_USERNAME, "")},
                ): str,
                vol.Optional(CONF_MQTT_PASSWORD): _PASSWORD_SELECTOR,
            }
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> FlameBossOptionsFlow:
        """Create the options flow."""
        return FlameBossOptionsFlow(config_entry)

    def _schema(self, user_input: dict | None = None) -> vol.Schema:
        user_input = user_input or {}
        return vol.Schema(
            {
                vol.Required(CONF_MQTT_HOST, default=user_input.get(CONF_MQTT_HOST, DEFAULT_MQTT_HOST)): str,
                vol.Required(CONF_MQTT_PORT, default=user_input.get(CONF_MQTT_PORT, DEFAULT_MQTT_PORT)): int,
                vol.Optional(
                    CONF_MQTT_USERNAME,
                    description={"suggested_value": user_input.get(CONF_MQTT_USERNAME, "")},
                ): str,
                vol.Optional(CONF_MQTT_PASSWORD): _PASSWORD_SELECTOR,
                vol.Optional(CONF_DEVICE_IDS, default=user_input.get(CONF_DEVICE_IDS, "")): str,
            }
        )


class FlameBossOptionsFlow(config_entries.OptionsFlowWithReload):
    """Options flow for Flame Boss: lets the device ID allowlist be edited.

    Subclassing OptionsFlowWithReload (rather than plain OptionsFlow) makes
    HA reload the entry safely via its own state machine after options are
    saved, so a changed device list actually re-subscribes MQTT topics and
    re-seeds entities instead of silently doing nothing until a manual
    restart.
    """

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input: dict | None = None) -> ConfigFlowResult:
        if user_input is not None:
            options = dict(self._config_entry.options)
            options[CONF_DEVICE_IDS] = _parse_device_ids(user_input.get(CONF_DEVICE_IDS, ""))
            return self.async_create_entry(title="", data=options)

        existing_ids = self._config_entry.options.get(CONF_DEVICE_IDS)
        if existing_ids is None:
            existing_ids = self._config_entry.data.get(CONF_DEVICE_IDS, [])
        default_ids = ",".join(str(i) for i in existing_ids)

        schema = vol.Schema(
            {
                vol.Optional(CONF_DEVICE_IDS, default=default_ids): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

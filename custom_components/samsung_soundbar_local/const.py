DOMAIN = "soundbar_local"

PLATFORMS = ["button", "media_player"]

CONF_VERIFY_SSL = "verify_ssl"
CONF_VOLUME_POLL_INTERVAL = "volume_poll_interval"

# The volume alone (1 request) is polled this often, so a change made with the
# remote, the SmartThings app or another client shows up almost immediately.
# Configurable in the integration options.
DEFAULT_VOLUME_POLL_INTERVAL = 0.3  # seconds
MIN_VOLUME_POLL_INTERVAL = 0.2  # seconds
MAX_VOLUME_POLL_INTERVAL = 10  # seconds

# Power, volume and mute (3 requests) are read this often.
FAST_REFRESH_INTERVAL = 1  # seconds

# Slow-changing values (input, sound mode, codec, identifier) are only re-read this often.
FULL_REFRESH_INTERVAL = 10  # seconds

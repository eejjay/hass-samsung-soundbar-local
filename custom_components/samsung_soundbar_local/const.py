DOMAIN = "soundbar_local"

PLATFORMS = ["button", "media_player"]

# The coordinator polls the cheap, fast-changing values (power, volume, mute)
# this often, so changes made with the remote or the SmartThings app show up quickly.
DEFAULT_POLL_INTERVAL = 1  # seconds

# Slow-changing values (input, sound mode, codec, identifier) are only re-read this often.
FULL_REFRESH_INTERVAL = 10  # seconds

CONF_VERIFY_SSL = "verify_ssl"

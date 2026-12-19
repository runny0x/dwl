#define MACHINE_BRIGHTNESS_KEYS \
 { 0, XKB_KEY_XF86MonBrightnessUp, spawn, SHCMD("brightnessctl set +3%") }, \
 { 0, XKB_KEY_XF86MonBrightnessDown, spawn, SHCMD("brightnessctl set 3%-") },

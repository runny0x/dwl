#define BROWSER_CMD "firefox"
#define BROWSER_PRIVATE_FLAG "--private-window"
#define POWER_MENU "wdmenu-sys-runit"
#define MACHINE_BRIGHTNESS_KEYS \
 { 0, XKB_KEY_XF86MonBrightnessUp, spawn, SHCMD("brightnessctl set +3%") }, \
 { 0, XKB_KEY_XF86MonBrightnessDown, spawn, SHCMD("brightnessctl set 3%-") },

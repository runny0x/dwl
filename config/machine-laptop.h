#define BROWSER_CMD "brave-origin-nightly"
#define BROWSER_PRIVATE_FLAG "--incognito"
#define POWER_MENU "wdmenu-sys-runit"
#define MACHINE_BRIGHTNESS_KEYS \
 { 0, XKB_KEY_XF86MonBrightnessUp, spawn, SHCMD("brightnessctl -d intel_backlight set +5%") }, \
 { 0, XKB_KEY_XF86MonBrightnessDown, spawn, SHCMD("brightnessctl -d intel_backlight set 5%-") },

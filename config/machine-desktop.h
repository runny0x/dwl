#define BROWSER_CMD "firefox"
#define BROWSER_PRIVATE_FLAG "--private-window"
#define POWER_MENU "wdmenu-sys-runit"
#define MACHINE_BRIGHTNESS_KEYS \
 { 0, XKB_KEY_XF86AudioPrev, spawn, SHCMD("bright up") }, \
 { 0, XKB_KEY_XF86AudioStop, spawn, SHCMD("bright down") },

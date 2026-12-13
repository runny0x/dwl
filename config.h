/* Taken from https://github.com/djpohly/dwl/issues/466 */
#define COLOR(hex)    { ((hex >> 24) & 0xFF) / 255.0f, \
                        ((hex >> 16) & 0xFF) / 255.0f, \
                        ((hex >> 8) & 0xFF) / 255.0f, \
                        (hex & 0xFF) / 255.0f }
/* appearance */
static const int sloppyfocus               = 1;  /* focus follows mouse */
static const int bypass_surface_visibility = 0;  /* 1 means idle inhibitors will disable idle tracking even if it's surface isn't visible  */
static const unsigned int borderpx         = 2;  /* border pixel of windows */
static const unsigned int snap             = 32; /* snap pixel */
static const float rootcolor[]             = COLOR(0x222222ff);
static const int showbar                   = 1; /* 0 means no bar */
static const int topbar                    = 1; /* 0 means bottom bar */
static const char *fonts[]                 = {"monospace:size=11", "NotoColorEmoji:pixelsize=11:antialias=true:autohint=true"};
/* This conforms to the xdg-protocol. Set the alpha to zero to restore the old behavior */
static const float fullscreen_bg[]         = {0.0f, 0.0f, 0.0f, 1.0f}; /* You can also use glsl colors */
static uint32_t colors[][3]                = {
	/*               fg          bg          border    */
	[SchemeNorm] = { 0xc7ccd1ff, 0x111315ff, 0x808c81ff },
	[SchemeSel]  = { 0xf4f4f6ff, 0x2a2d31ff, 0x50fa7bff },
	[SchemeUrg]  = { 0,          0,          0x770000ff },
	[SchemeTitle] = { 0xf4f4f6ff, 0x1c1f24ff, 0x2a2d31ff },
};

/* tagging */
static char *tags[] = { "1", "2", "3", "4", "5", "6", "7", "8", "9" };

/* logging */
static int log_level = WLR_ERROR;

static const Rule rules[] = {
	/* app_id             title       tags mask     isfloating   monitor  isterm noswallow */
	{ "kitty",            NULL,       0,            0,           -1,      1,     0 },
	{ "foot",             NULL,       0,            0,           -1,      1,     0 },
	{ "spterm",           NULL,       0,            1,           -1,      1,     0 },
	{ "Gimp",             NULL,       1 << 8,       0,           -1,      0,     0 },
	{ NULL, "Event Tester",           0,            0,           -1,      0,     1 },
	/* Last so a matching title rule cannot make pinentry tiled. */
	{ "pinentry-gtk",     NULL,       0,            1,           -1,      0,     1 },
	{ "Pinentry-gtk",     NULL,       0,            1,           -1,      0,     1 },
    /* default/example rule: can be changed but cannot be eliminated; at least one rule must exist */
};

/* layout(s) */
static const Layout layouts[] = {
	/* symbol     arrange function */
	{ "[]=",      tile },
	{ "><>",      NULL },    /* no layout function means floating behavior */
	{ "[M]",      monocle },
	{ "TTT",      bstack },
	{ "[D]",      deck },
	{ "[@]",      spiral },
	{ "[\\]",      dwindle },
	{ "|M|",      centeredmaster },
	{ ">M>",      centeredfloatingmaster },
};

/* monitors */
/* (x=-1, y=-1) is reserved as an "autoconfigure" monitor position indicator
 * WARNING: negative values other than (-1, -1) cause problems with Xwayland clients due to
 * https://gitlab.freedesktop.org/xorg/xserver/-/issues/899 */
 
/* Prefer highest refresh rate at the preferred resolution */
static const int prefer_highest_refresh = 1;
static const MonitorRule monrules[] = {
   /* name        mfact  nmaster scale layout       rotate/reflect                x    y
    * example of a HiDPI laptop monitor:
    { "eDP-1",    0.5f,  1,      2,    &layouts[0], WL_OUTPUT_TRANSFORM_NORMAL,   -1,  -1 }, */
	{ NULL,       0.55f, 1,      1,    &layouts[0], WL_OUTPUT_TRANSFORM_NORMAL,   -1,  -1 },
	/* default monitor rule: can be changed but cannot be eliminated; at least one monitor rule must exist */
};

/* keyboard */
static const struct xkb_rule_names xkb_rules = {
	/* can specify fields: rules, model, layout, variant, options */
	/* example:
	.options = "ctrl:nocaps",
	*/
	.layout = "us",
	.variant = "altgr-intl",
	.options = NULL,
};

static const int repeat_rate = 25;
static const int repeat_delay = 600;

/* Trackpad */
static const int tap_to_click = 1;
static const int tap_and_drag = 1;
static const int drag_lock = 1;
static const int natural_scrolling = 0;
static const int disable_while_typing = 1;
static const int left_handed = 0;
static const int middle_button_emulation = 0;
/* You can choose between:
LIBINPUT_CONFIG_SCROLL_NO_SCROLL
LIBINPUT_CONFIG_SCROLL_2FG
LIBINPUT_CONFIG_SCROLL_EDGE
LIBINPUT_CONFIG_SCROLL_ON_BUTTON_DOWN
*/
static const enum libinput_config_scroll_method scroll_method = LIBINPUT_CONFIG_SCROLL_2FG;

/* You can choose between:
LIBINPUT_CONFIG_CLICK_METHOD_NONE
LIBINPUT_CONFIG_CLICK_METHOD_BUTTON_AREAS
LIBINPUT_CONFIG_CLICK_METHOD_CLICKFINGER
*/
static const enum libinput_config_click_method click_method = LIBINPUT_CONFIG_CLICK_METHOD_BUTTON_AREAS;

/* You can choose between:
LIBINPUT_CONFIG_SEND_EVENTS_ENABLED
LIBINPUT_CONFIG_SEND_EVENTS_DISABLED
LIBINPUT_CONFIG_SEND_EVENTS_DISABLED_ON_EXTERNAL_MOUSE
*/
static const uint32_t send_events_mode = LIBINPUT_CONFIG_SEND_EVENTS_ENABLED;

/* You can choose between:
LIBINPUT_CONFIG_ACCEL_PROFILE_FLAT
LIBINPUT_CONFIG_ACCEL_PROFILE_ADAPTIVE
*/
static const enum libinput_config_accel_profile accel_profile = LIBINPUT_CONFIG_ACCEL_PROFILE_ADAPTIVE;
static const double accel_speed = 0.0;

/* You can choose between:
LIBINPUT_CONFIG_TAP_MAP_LRM -- 1/2/3 finger tap maps to left/right/middle
LIBINPUT_CONFIG_TAP_MAP_LMR -- 1/2/3 finger tap maps to left/middle/right
*/
static const enum libinput_config_tap_button_map button_map = LIBINPUT_CONFIG_TAP_MAP_LRM;

/* If you want to use the windows key for MODKEY, use WLR_MODIFIER_LOGO */
#define MODKEY WLR_MODIFIER_LOGO

#define TAGKEYS(KEY,TAG) \
	{ MODKEY,                    KEY,            view,            {.ui = 1 << TAG} }, \
	{ MODKEY|WLR_MODIFIER_CTRL,  KEY,            toggleview,      {.ui = 1 << TAG} }, \
	{ MODKEY|WLR_MODIFIER_SHIFT, KEY,            tag,             {.ui = 1 << TAG} }, \
	{ MODKEY|WLR_MODIFIER_CTRL|WLR_MODIFIER_SHIFT,KEY,toggletag,  {.ui = 1 << TAG} }

/* helper for spawning shell commands in the pre dwm-5.0 fashion */
#define SHCMD(cmd) { .v = (const char*[]){ "/bin/sh", "-c", cmd, NULL } }

#include "config/machine.h"

/* commands */
static const char *browsercmd[] = { BROWSER_CMD, NULL };
static const char *privatecmd[] = { BROWSER_CMD, BROWSER_PRIVATE_FLAG, NULL };
static const char *termcmd[] = { "/bin/sh", "-c", "exec foot -D \"$HOME\"", NULL };
static const char *scratchcmd[] = { "/bin/sh", "-c", "exec foot -D \"$HOME\" --app-id=spterm --window-size-pixels=1600x850", NULL };
static const char *menucmd[] = { "wdmenu-run", NULL };

static const Key keys[] = {
	/* modifier                  key                  function          argument */
	{ WLR_MODIFIER_CTRL,          XKB_KEY_space,       spawn,            {.v = menucmd} },
	{ MODKEY,                    XKB_KEY_p,           spawn,            SHCMD("passmenu") },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_p,           spawn,            SHCMD("otpmenu") },
	{ MODKEY,                    XKB_KEY_b,           spawn,            {.v = browsercmd} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_b,           spawn,            {.v = privatecmd} },
	{ MODKEY,                    XKB_KEY_Delete,      spawn,            SHCMD(POWER_MENU) },
	MACHINE_BRIGHTNESS_KEYS
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_w,           spawn,            SHCMD("exec foot -D \"$HOME\" nmtui") },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_r,           spawn,            SHCMD("exec foot -D \"$HOME\" htop") },
	{ MODKEY,                    XKB_KEY_F1,           spawn,            SHCMD("wdmenu-cheatsheets") },
	{ 0,                         XKB_KEY_Print,        spawn,            SHCMD("dwl-screenshot full") },
	{ WLR_MODIFIER_SHIFT,        XKB_KEY_Print,        spawn,            SHCMD("dwl-screenshot area") },
	{ WLR_MODIFIER_CTRL,         XKB_KEY_Print,        spawn,            SHCMD("dwl-screenshot save") },
	{ 0, XKB_KEY_XF86AudioMute,        spawn, SHCMD("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle") },
	{ 0, XKB_KEY_XF86AudioRaiseVolume, spawn, SHCMD("wpctl set-volume @DEFAULT_AUDIO_SINK@ 0%- && wpctl set-volume @DEFAULT_AUDIO_SINK@ 3%+") },
	{ 0, XKB_KEY_XF86AudioLowerVolume, spawn, SHCMD("wpctl set-volume @DEFAULT_AUDIO_SINK@ 0%+ && wpctl set-volume @DEFAULT_AUDIO_SINK@ 3%-") },
	{ MODKEY,                    XKB_KEY_e,           spawn,            SHCMD("bemoji") },
	{ MODKEY,                    XKB_KEY_n,           spawn,            SHCMD("wdmenu-notes") },
	{ MODKEY,                    XKB_KEY_c,           spawn,            SHCMD("dmenu-term") },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_c,           spawn,            SHCMD("dmenu-yazi") },
	{ MODKEY,                    XKB_KEY_Return,      spawn,            {.v = termcmd} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_Return,      togglescratch,    {.v = scratchcmd} },
	{ MODKEY,                    XKB_KEY_grave,       togglescratch,    {.v = scratchcmd} },
	{ MODKEY,                    XKB_KEY_a,           togglegaps,       {0} },
	{ MODKEY,                    XKB_KEY_s,           togglesticky,     {0} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_a,           defaultgaps,      {0} },
	{ MODKEY,                    XKB_KEY_z,           incrgaps,         {.i = +3} },
	{ MODKEY,                    XKB_KEY_x,           incrgaps,         {.i = -3} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_quotedbl,    togglesmartgaps,  {0} },
	{ MODKEY,                    XKB_KEY_Left,        focusstack,       {.i = -1} },
	{ MODKEY,                    XKB_KEY_Right,       focusstack,       {.i = +1} },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_Left,        shiftview,        {.i = -1} },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_j,           shiftview,        {.i = -1} },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_Right,       shiftview,        {.i = +1} },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_k,           shiftview,        {.i = +1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_Left,        shifttag,         {.i = -1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_h,           shifttag,         {.i = -1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_Right,       shifttag,         {.i = +1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_l,           shifttag,         {.i = +1} },
	{ MODKEY,                    XKB_KEY_backslash,   view,             {0} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_backslash,   togglebar,        {0} },
	{ MODKEY,                    XKB_KEY_j,           focusstack,       {.i = +1} },
	{ MODKEY,                    XKB_KEY_k,           focusstack,       {.i = -1} },
	{ MODKEY,                    XKB_KEY_v,           focusfirst,       {0} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_j,           pushstack,        {.i = +1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_k,           pushstack,        {.i = -1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_v,           pushstack,        {0} },
	{ MODKEY,                    XKB_KEY_o,           incnmaster,       {.i = +1} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_o,           incnmaster,       {.i = -1} },
	{ MODKEY,                    XKB_KEY_h,           setmfact,         {.f = -0.05f} },
	{ MODKEY,                    XKB_KEY_l,           setmfact,         {.f = +0.05f} },
	{ MODKEY,                    XKB_KEY_space,       zoom,             {0} },
	{ MODKEY,                    XKB_KEY_Tab,         view,             {0} },
	{ MODKEY,                    XKB_KEY_q,           killclient,       {0} },
	{ MODKEY,                    XKB_KEY_t,           spawn,            SHCMD("tmux-menu") },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_t,           setlayout,        {.v = &layouts[0]} },
	{ MODKEY,                    XKB_KEY_u,           setlayout,        {.v = &layouts[4]} },
	{ MODKEY,                    XKB_KEY_y,           setlayout,        {.v = &layouts[5]} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_y,           setlayout,        {.v = &layouts[6]} },
	{ MODKEY,                    XKB_KEY_i,           setlayout,        {.v = &layouts[7]} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_i,           setlayout,        {.v = &layouts[8]} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_f,           setlayout,        {.v = &layouts[1]} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_u,           setlayout,        {.v = &layouts[2]} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_space,       togglefloating,   {0} },
	{ MODKEY,                    XKB_KEY_f,           togglefullscreen, {0} },
	{ MODKEY,                    XKB_KEY_0,           view,             {.ui = ~0} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_0,           tag,              {.ui = ~0} },
	{ MODKEY,                    XKB_KEY_slash,        spawn,            SHCMD("mpc toggle") },
	{ MODKEY,                    XKB_KEY_comma,        spawn,            SHCMD("mpc prev") },
	{ MODKEY,                    XKB_KEY_period,       spawn,            SHCMD("mpc next") },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_comma,       focusmon,         {.i = WLR_DIRECTION_LEFT} },
	{ MODKEY|WLR_MODIFIER_CTRL,  XKB_KEY_period,      focusmon,         {.i = WLR_DIRECTION_RIGHT} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_comma,       tagmon,           {.i = WLR_DIRECTION_LEFT} },
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_period,      tagmon,           {.i = WLR_DIRECTION_RIGHT} },
	TAGKEYS(                     XKB_KEY_1,           0),
	TAGKEYS(                     XKB_KEY_2,           1),
	TAGKEYS(                     XKB_KEY_3,           2),
	TAGKEYS(                     XKB_KEY_4,           3),
	TAGKEYS(                     XKB_KEY_5,           4),
	TAGKEYS(                     XKB_KEY_6,           5),
	TAGKEYS(                     XKB_KEY_7,           6),
	TAGKEYS(                     XKB_KEY_8,           7),
	TAGKEYS(                     XKB_KEY_9,           8),
	{ MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_q,           quit,             {0} },

	/* Ctrl-Alt-Backspace and Ctrl-Alt-Fx used to be handled by X server */
	{ WLR_MODIFIER_CTRL|WLR_MODIFIER_ALT,XKB_KEY_BackSpace, quit, {0} },
	/* Ctrl-Alt-Fx is used to switch to another VT, if you don't know what a VT is
	 * do not remove them.
	 */
#define CHVT(n) { WLR_MODIFIER_CTRL|WLR_MODIFIER_ALT,XKB_KEY_F##n, chvt, {.ui = (n)} }
	CHVT(1), CHVT(2), CHVT(3), CHVT(4), CHVT(5), CHVT(6),
	CHVT(7), CHVT(8), CHVT(9), CHVT(10), CHVT(11), CHVT(12),
};

static const Button buttons[] = {
	{ ClkTitle,    0,      BTN_MIDDLE, zoom,           {0} },
	{ ClkRoot,     0,      BTN_MIDDLE, togglebar,      {0} },
	{ ClkClient,   MODKEY, BTN_LEFT,   moveresize,     {.ui = CurMove} },
	{ ClkClient,   MODKEY, BTN_MIDDLE, defaultgaps,    {0} },
	{ ClkClient,   MODKEY, BTN_RIGHT,  moveresize,     {.ui = CurResize} },
	{ ClkTagBar,   0,      BTN_LEFT,   view,           {0} },
	{ ClkTagBar,   0,      BTN_RIGHT,  toggleview,     {0} },
	{ ClkTagBar,   MODKEY, BTN_LEFT,   tag,            {0} },
	{ ClkTagBar,   MODKEY, BTN_RIGHT,  toggletag,      {0} },

};

static const Axis axes[] = {
	{ MODKEY, AxisUp,   incrgaps, {.i = +1} },
	{ MODKEY, AxisDown, incrgaps, {.i = -1} },
};

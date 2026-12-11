#include <assert.h>
#include <stdint.h>
#include <fcft/fcft.h>

static const struct fcft_glyph *
raster_without_ellipsis(struct fcft_font *font, uint32_t cp, enum fcft_subpixel subpixel)
{
	if (cp == 0x2026)
		return NULL;
	return fcft_rasterize_char_utf32(font, cp, subpixel);
}
#define fcft_rasterize_char_utf32 raster_without_ellipsis
#include "../drwl.h"
#undef fcft_rasterize_char_utf32

int main(void)
{
	const char *fonts[] = {"monospace:size=10"};
	uint32_t colors[] = {0xffffffff, 0x000000ff, 0x000000ff};
	Drwl *drw;
	assert(drwl_init());
	assert((drw = drwl_create()));
	assert(drwl_font_create(drw, 1, fonts, NULL));
	assert(drwl_image_create(drw, 200, 30, NULL));
	drwl_setscheme(drw, colors);
	drwl_text(drw, 0, 0, 200, 30, 0, "hello", 0);
	drwl_text(drw, 0, 0, 5, 30, 0, "hello", 0);
	assert(drwl_font_getwidth(drw, "hello") > 0);
	drwl_destroy(drw);
	drwl_fini();
	return 0;
}

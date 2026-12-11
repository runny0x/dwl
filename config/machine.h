/* Desktop is the default. Define DWL_LAPTOP in CPPFLAGS for the laptop. */
#ifdef DWL_LAPTOP
#include "machine-laptop.h"
#else
#include "machine-desktop.h"
#endif

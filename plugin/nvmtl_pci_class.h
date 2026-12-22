/*
 * <wtl> project: xegfx | author: watchthelight </wtl>
 * SPDX-License-Identifier: BSD-2-Clause
 */
#ifndef NVMTL_PCI_CLASS_H
#define NVMTL_PCI_CLASS_H
#include <stdint.h>
/*
 * The "class-code" property of an IOPCIDevice is four bytes, little endian: base class, sub class, interface, 0 (the
 * value read as a uint32_t has the base class in bits 16 to 23). Base class 3 is a display controller (VGA 0x0300,
 * 3D 0x0302, other 0x0380). Wi-Fi, Ethernet and the PCH functions of the same vendor are not.
 */
static inline int nvmtl_pci_class_is_display(uint32_t class_code)
{
    return ((class_code >> 16) & 0xff) == 0x03;
}
#endif

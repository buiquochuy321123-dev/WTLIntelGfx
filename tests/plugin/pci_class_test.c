/* <wtl> project: xegfx | author: watchthelight </wtl> */
/* Host test for plugin/nvmtl_pci_class.h */
#include <stdio.h>
#include "nvmtl_pci_class.h"

static int fails;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

int main(void)
{
    CHECK(nvmtl_pci_class_is_display(0x030000));    /* VGA, the iGPU of the Legion */
    CHECK(nvmtl_pci_class_is_display(0x038000));    /* other display controller */
    CHECK(nvmtl_pci_class_is_display(0x030200));    /* 3D controller */
    CHECK(!nvmtl_pci_class_is_display(0x028000));   /* network, other: Wi-Fi */
    CHECK(!nvmtl_pci_class_is_display(0x020000));   /* Ethernet */
    CHECK(!nvmtl_pci_class_is_display(0x060400));   /* PCI bridge */
    CHECK(!nvmtl_pci_class_is_display(0x0c0330));   /* USB controller (Thunderbolt) */
    CHECK(!nvmtl_pci_class_is_display(0x010802));   /* NVMe */
    CHECK(!nvmtl_pci_class_is_display(0));
    printf(fails ? "pci_class_test: %d failures\n" : "pci_class_test: ok\n", fails);
    return fails != 0;
}

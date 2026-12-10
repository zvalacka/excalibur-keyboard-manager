// SPDX-License-Identifier: GPL-2.0-or-later
/*
 * Native Linux WMI driver for Casper Excalibur G770 keyboard backlight
 */

#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/wmi.h>
#include <linux/acpi.h>
#include <linux/device.h>
#include <linux/slab.h>

#define EXCALIBUR_WMI_GUID "644C5791-B7B0-4123-A90B-E93876E0DAAD"

/*
 * Casper WMI method buffer:
 *   a0: direction (0xfa00 READ, 0xfb00 WRITE)
 *   a1: command (0x0100 SET_LED)
 *   a2: zone_id (0x03=Left, 0x04=Middle, 0x05=Right, 0x06=All, 0x07=Corners)
 *   a3: packed 32-bit value: (mode << 28) | (brightness << 24) | (R << 16) | (G << 8) | B
 */
struct excalibur_wmi_args {
	u16 a0;
	u16 a1;
	u32 a2;
	u32 a3;
	u32 a4;
	u32 a5;
	u32 a6;
	u32 rev0;
	u32 rev1;
} __packed;

static int excalibur_wmi_set(struct wmi_device *wdev, u32 zone_id, u32 data)
{
	struct excalibur_wmi_args args = {
		.a0 = 0xfb00,
		.a1 = 0x0100,
		.a2 = zone_id,
		.a3 = data,
	};
	struct acpi_buffer input = { sizeof(args), &args };
	acpi_status status;

	status = wmidev_block_set(wdev, 0, &input);
	if (ACPI_FAILURE(status)) {
		dev_err(&wdev->dev, "WMI evaluate failed: %s\n",
			acpi_format_exception(status));
		return -EIO;
	}
	return 0;
}

/*
 * sysfs: write "<zone> <mode> <brightness> <r> <g> <b>"
 * Example: "0 1 2 255 0 128"
 */
static ssize_t kbd_rgb_store(struct device *dev,
			     struct device_attribute *attr,
			     const char *buf, size_t count)
{
	struct wmi_device *wdev = container_of(dev, struct wmi_device, dev);
	unsigned int zone, mode, brightness, r, g, b;
	u32 packed;
	int ret;

	if (sscanf(buf, "%u %u %u %u %u %u",
		   &zone, &mode, &brightness, &r, &g, &b) != 6)
		return -EINVAL;

	if (r > 255 || g > 255 || b > 255 || brightness > 2 || mode > 7 || zone > 3)
		return -EINVAL;

	/* Zone 0 = All (0x06), 1 = Left (0x05), 2 = Mid (0x04), 3 = Right (0x03) */
	static const u32 zone_map[4] = { 0x06, 0x05, 0x04, 0x03 };
	u32 wmi_zone = zone_map[zone];
	/* Pack: [mode(4bit) | brightness(4bit)] in top byte, then R, G, B */
	packed = (((mode & 0x0F) << 4) | (brightness & 0x0F)) << 24 |
		 ((r & 0xFF) << 16) |
		 ((g & 0xFF) << 8) |
		 (b & 0xFF);

	ret = excalibur_wmi_set(wdev, wmi_zone, packed);
	if (ret)
		return ret;

	return count;
}

static DEVICE_ATTR_WO(kbd_rgb);

static struct attribute *excalibur_wmi_attrs[] = {
	&dev_attr_kbd_rgb.attr,
	NULL,
};
ATTRIBUTE_GROUPS(excalibur_wmi);

static int excalibur_wmi_probe(struct wmi_device *wdev, const void *context)
{
	dev_info(&wdev->dev, "Excalibur G770 WMI keyboard backlight driver loaded\n");
	return 0;
}

static void excalibur_wmi_remove(struct wmi_device *wdev)
{
	dev_info(&wdev->dev, "Excalibur G770 WMI keyboard backlight driver unloaded\n");
}

static const struct wmi_device_id excalibur_wmi_id_table[] = {
	{ .guid_string = EXCALIBUR_WMI_GUID },
	{ }
};
MODULE_DEVICE_TABLE(wmi, excalibur_wmi_id_table);

static struct wmi_driver excalibur_wmi_driver = {
	.driver = {
		.name = "excalibur-wmi",
		.dev_groups = excalibur_wmi_groups,
	},
	.id_table = excalibur_wmi_id_table,
	.probe = excalibur_wmi_probe,
	.remove = excalibur_wmi_remove,
};

module_wmi_driver(excalibur_wmi_driver);

MODULE_AUTHOR("zvalacka");
MODULE_DESCRIPTION("Native Linux WMI driver for Casper Excalibur G770 keyboard RGB");
MODULE_LICENSE("GPL");

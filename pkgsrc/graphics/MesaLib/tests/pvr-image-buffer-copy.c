/* SPDX-License-Identifier: BSD-2-Clause */
/* Copyright (c) 2026 EmberBSD contributors. */
/* Origin: EmberBSD bounded Vulkan transfer diagnostic, AI-assisted. */
#include <vulkan/vulkan.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(call)                                                            \
	do {                                                                   \
		VkResult result_ = (call);                                     \
		if (result_ != VK_SUCCESS) {                                   \
			fprintf(stderr, "%s: VkResult %d\n", #call, result_);  \
			exit(1);                                               \
		}                                                              \
	} while (0)

static VkDevice device;
static VkQueue queue;
static VkCommandPool pool;
static VkPhysicalDeviceMemoryProperties memory_properties;

static VkDeviceMemory
allocate(VkMemoryRequirements need, VkMemoryPropertyFlags want)
{
	VkMemoryAllocateInfo info = {
	    .sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
	    .allocationSize = need.size,
	};
	VkDeviceMemory memory;
	uint32_t i;

	for (i = 0; i < memory_properties.memoryTypeCount; i++)
		if ((need.memoryTypeBits & (1u << i)) &&
		    (memory_properties.memoryTypes[i].propertyFlags & want) ==
		    want)
			break;
	info.memoryTypeIndex = i;
	CHECK(vkAllocateMemory(device, &info, NULL, &memory));
	return memory;
}

/* Submit one copy between the buffer and the image and wait for it. */
static void
copy(VkImage image, VkBuffer buffer, VkBufferImageCopy region,
    VkImageLayout from, VkImageLayout to)
{
	VkCommandBufferAllocateInfo allocate_info = {
	    .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
	    .commandPool = pool,
	    .commandBufferCount = 1,
	};
	VkCommandBufferBeginInfo begin = {
	    .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,
	};
	VkImageMemoryBarrier barrier = {
	    .sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,
	    .srcAccessMask = VK_ACCESS_MEMORY_WRITE_BIT,
	    .dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT |
		VK_ACCESS_TRANSFER_WRITE_BIT,
	    .oldLayout = from,
	    .newLayout = to,
	    .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
	    .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
	    .image = image,
	    .subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 },
	};
	VkSubmitInfo submit = {
	    .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
	    .commandBufferCount = 1,
	};
	VkFenceCreateInfo fence_info = {
	    .sType = VK_STRUCTURE_TYPE_FENCE_CREATE_INFO,
	};
	VkCommandBuffer command;
	VkFence fence;

	CHECK(vkAllocateCommandBuffers(device, &allocate_info, &command));
	CHECK(vkBeginCommandBuffer(command, &begin));
	vkCmdPipelineBarrier(command, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
	    VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, NULL, 0, NULL, 1, &barrier);
	if (to == VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
		vkCmdCopyBufferToImage(command, buffer, image, to, 1, &region);
	else
		vkCmdCopyImageToBuffer(command, image, to, buffer, 1, &region);
	CHECK(vkEndCommandBuffer(command));
	CHECK(vkCreateFence(device, &fence_info, NULL, &fence));
	submit.pCommandBuffers = &command;
	CHECK(vkQueueSubmit(queue, 1, &submit, fence));
	CHECK(vkWaitForFences(device, 1, &fence, VK_TRUE, 5000000000ull));
	vkDestroyFence(device, fence, NULL);
	vkFreeCommandBuffers(device, pool, 1, &command);
}

static uint8_t
pattern(size_t i)
{
	return (uint32_t)i * 2654435761u >> 13;
}

int
main(int argc, char **argv)
{
	unsigned long value[5] = { 0, 0, 0, 0, 4 };

	if (argc < 4 || argc > 6) {
		fprintf(stderr, "usage: pvr-image-buffer-copy "
		    "WIDTH HEIGHT ROW [OFFSET [1|4]]\n");
		return 2;
	}
	for (int i = 1; i < argc; i++) {
		char *end;

		value[i - 1] = strtoul(argv[i], &end, 10);
		if (*end)
			return 2;
	}
	const uint32_t width = value[0], height = value[1], row = value[2];
	const uint32_t offset = value[3], bpp = value[4];

	if (!width || width > 1024 || !height || height > 1024 ||
	    row < width || row > 2048 || offset > 4096 ||
	    (bpp != 1 && bpp != 4) || offset % bpp)
		return 2;

	VkApplicationInfo application = {
	    .sType = VK_STRUCTURE_TYPE_APPLICATION_INFO,
	    .pApplicationName = "Ember transfer probe",
	    .apiVersion = VK_API_VERSION_1_0,
	};
	VkInstanceCreateInfo instance_info = {
	    .sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,
	    .pApplicationInfo = &application,
	};
	VkInstance instance;
	CHECK(vkCreateInstance(&instance_info, NULL, &instance));
	uint32_t count = 16;
	VkPhysicalDevice devices[16], physical = VK_NULL_HANDLE;
	CHECK(vkEnumeratePhysicalDevices(instance, &count, devices));
	for (uint32_t i = 0; i < count; i++) {
		VkPhysicalDeviceProperties properties;

		vkGetPhysicalDeviceProperties(devices[i], &properties);
		if (properties.vendorID == 0x1010 &&
		    strstr(properties.deviceName, "GE8300")) {
			physical = devices[i];
			printf("GPU %s\n", properties.deviceName);
			break;
		}
	}
	if (!physical)
		return 1;
	vkGetPhysicalDeviceMemoryProperties(physical, &memory_properties);

	const float priority = 1.0f;
	VkDeviceQueueCreateInfo queue_info = {
	    .sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,
	    .queueCount = 1,
	    .pQueuePriorities = &priority,
	};
	VkDeviceCreateInfo device_info = {
	    .sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,
	    .queueCreateInfoCount = 1,
	    .pQueueCreateInfos = &queue_info,
	};
	VkCommandPoolCreateInfo pool_info = {
	    .sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,
	};
	CHECK(vkCreateDevice(physical, &device_info, NULL, &device));
	vkGetDeviceQueue(device, 0, 0, &queue);
	CHECK(vkCreateCommandPool(device, &pool_info, NULL, &pool));

	/* Guard bytes follow the last row. */
	const size_t size = offset + (size_t)row * (height + 1) * bpp;
	VkImageCreateInfo image_info = {
	    .sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO,
	    .imageType = VK_IMAGE_TYPE_2D,
	    .format = bpp == 1 ? VK_FORMAT_R8_UNORM : VK_FORMAT_R8G8B8A8_UNORM,
	    .extent = { width, height, 1 },
	    .mipLevels = 1,
	    .arrayLayers = 1,
	    .samples = VK_SAMPLE_COUNT_1_BIT,
	    .usage = VK_IMAGE_USAGE_TRANSFER_SRC_BIT |
		VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_SAMPLED_BIT,
	};
	VkBufferCreateInfo buffer_info = {
	    .sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,
	    .size = size,
	    .usage = VK_BUFFER_USAGE_TRANSFER_SRC_BIT |
		VK_BUFFER_USAGE_TRANSFER_DST_BIT,
	};
	VkMemoryRequirements need;
	VkImage image;
	VkBuffer buffer;
	uint8_t *map, *want;

	CHECK(vkCreateImage(device, &image_info, NULL, &image));
	vkGetImageMemoryRequirements(device, image, &need);
	CHECK(vkBindImageMemory(device, image,
	    allocate(need, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT), 0));
	CHECK(vkCreateBuffer(device, &buffer_info, NULL, &buffer));
	vkGetBufferMemoryRequirements(device, buffer, &need);
	VkDeviceMemory memory = allocate(need,
	    VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
	    VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
	CHECK(vkBindBufferMemory(device, buffer, memory, 0));
	CHECK(vkMapMemory(device, memory, 0, VK_WHOLE_SIZE, 0, (void **)&map));

	VkBufferImageCopy region = {
	    .imageSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 },
	    .imageExtent = { width, height, 1 },
	};
	for (size_t i = 0; i < (size_t)width * height * bpp; i++)
		map[i] = pattern(i);
	copy(image, buffer, region, VK_IMAGE_LAYOUT_UNDEFINED,
	    VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);

	memset(map, 0xaa, size);
	region.bufferOffset = offset;
	region.bufferRowLength = row;
	copy(image, buffer, region, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
	    VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL);
	/*
	 * A reset job can signal its fence.  The next submission reports the
	 * lost device, so repeat the copy before the check.
	 */
	copy(image, buffer, region, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
	    VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL);

	if ((want = malloc(size)) == NULL)
		return 1;
	memset(want, 0xaa, size);
	for (size_t y = 0; y < height; y++)
		for (size_t x = 0; x < (size_t)width * bpp; x++)
			want[offset + y * row * bpp + x] =
			    pattern(y * width * bpp + x);
	for (size_t i = 0; i < size; i++)
		if (map[i] != want[i]) {
			fprintf(stderr, "byte %zu: %#x, want %#x\n",
			    i, map[i], want[i]);
			return 1;
		}
	printf("PASS %ux%u row=%u offset=%u bpp=%u\n",
	    width, height, row, offset, bpp);
	return 0;
}

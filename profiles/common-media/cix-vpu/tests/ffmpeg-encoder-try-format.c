/* SPDX-License-Identifier: BSD-2-Clause */
/* Exercise the actual raw-format probe with an ioctl consumer on the target ABI. */
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include "libavcodec/v4l2_context.c"

static unsigned wanted_width, wanted_height;
static unsigned response_width, response_height;
static unsigned calls, correct_requests;

int __wrap_ioctl(int fd, unsigned long command, ...)
{
    va_list ap;
    struct v4l2_format *f;
    assert(fd == 7 && command == VIDIOC_TRY_FMT);
    va_start(ap, command);
    f = va_arg(ap, struct v4l2_format *);
    va_end(ap);
    assert(V4L2_TYPE_IS_OUTPUT(f->type));
    int mp = V4L2_TYPE_IS_MULTIPLANAR(f->type);
    unsigned width = v4l2_get_width(f), height = v4l2_get_height(f);
    unsigned code = mp ? f->fmt.pix_mp.pixelformat : f->fmt.pix.pixelformat;
    unsigned stride = mp ? f->fmt.pix_mp.plane_fmt[0].bytesperline : f->fmt.pix.bytesperline;
    unsigned size = mp ? f->fmt.pix_mp.plane_fmt[0].sizeimage : f->fmt.pix.sizeimage;
    printf("TRY_FMT %s NV12 request %ux%u stride %u size %u, response %ux%u\n",
           mp ? "mplane" : "single", width, height, stride, size, response_width, response_height);
    calls++;
    if (width == wanted_width && height == wanted_height &&
        code == V4L2_PIX_FMT_NV12 && !stride && !size)
        correct_requests++;

    stride = response_width + 64;
    size = stride * (response_height + (response_height + 1) / 2);
    if (mp) {
        f->fmt.pix_mp.width = response_width;
        f->fmt.pix_mp.height = response_height;
        f->fmt.pix_mp.num_planes = 1;
        f->fmt.pix_mp.plane_fmt[0].bytesperline = stride;
        f->fmt.pix_mp.plane_fmt[0].sizeimage = size;
    } else {
        f->fmt.pix.width = response_width;
        f->fmt.pix.height = response_height;
        f->fmt.pix.bytesperline = stride;
        f->fmt.pix.sizeimage = size;
    }
    return 0;
}

static void probe(enum v4l2_buf_type type, unsigned width, unsigned height)
{
    V4L2m2mContext context = { .fd = 7 };
    V4L2Context *output = &context.output;
    output->type = type;
    output->av_codec_id = AV_CODEC_ID_RAWVIDEO;
    output->width = wanted_width = width;
    output->height = wanted_height = height;

    /* Reject the first candidate's changed geometry, then retry with the same
     * context. The next device must not inherit its predecessor's reply. */
    response_width = width == 128 ? 2048 : 128;
    response_height = height == 128 ? 1500 : 128;
    assert(v4l2_try_raw_format(output, AV_PIX_FMT_NV12) == AVERROR(EINVAL));
    response_width = width;
    response_height = height;
    assert(v4l2_try_raw_format(output, AV_PIX_FMT_NV12) == 0);
}

int main(void)
{
    const enum v4l2_buf_type types[] = {
        V4L2_BUF_TYPE_VIDEO_OUTPUT, V4L2_BUF_TYPE_VIDEO_OUTPUT_MPLANE
    };
    for (unsigned i = 0; i < sizeof(types) / sizeof(types[0]); i++) {
        probe(types[i], 2048, 1500);
        probe(types[i], 128, 128);
    }
    if (calls != 8 || correct_requests != calls) {
        fprintf(stderr, "FAIL: %u of %u raw requests carried the original geometry and clean layout\n",
                correct_requests, calls);
        return 1;
    }
    puts("PASS: both queues request the input geometry on fresh open and every retry; padded replies accepted");
    return 0;
}

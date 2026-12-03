/* SPDX-License-Identifier: BSD-2-Clause */
/* CPU-only regression on the actual FFmpeg encoder copy. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "libavcodec/v4l2_buffers.c"

int main(void)
{
    uint8_t y[4][12], uv[2][10], data[6][8];
    memset(y, 0x99, sizeof(y));
    memset(uv, 0x88, sizeof(uv));
    for (int row = 0; row < 4; row++)
        memset(y[row], row + 1, 4);
    for (int row = 0; row < 2; row++)
        memset(uv[row], 10 + row, 4);
    V4L2Context context = {0};
    context.format.type = V4L2_BUF_TYPE_VIDEO_OUTPUT;
    context.format.fmt.pix = (struct v4l2_pix_format){
        .width = 4, .height = 4, .pixelformat = V4L2_PIX_FMT_NV12, .bytesperline = 8
    };
    V4L2Buffer buf = {.context = &context, .num_planes = 1};
    buf.buf.type = V4L2_BUF_TYPE_VIDEO_OUTPUT;
    buf.plane_info[0].bytesperline = 8;
    buf.plane_info[0].length = sizeof(data);
    buf.plane_info[0].mm_addr = data;
    AVFrame frame = {.format = AV_PIX_FMT_NV12, .width = 4, .height = 4};
    frame.linesize[0] = sizeof(y[0]);
    frame.linesize[1] = sizeof(uv[0]);
    frame.data[0] = y[0];
    frame.data[1] = uv[0];
    for (int flipped = 0; flipped < 2; flipped++) {
        memset(data, 0xaa, sizeof(data));
        assert(v4l2_buffer_swframe_to_buf(&frame, &buf) == 0);
        assert(buf.buf.bytesused == sizeof(data));
        for (int row = 0; row < 6; row++) {
            uint8_t expected = row < 4 ? (flipped ? 4 - row : row + 1) :
                                         (flipped ? 15 - row : row + 6);
            for (int col = 0; col < 8; col++)
                assert(data[row][col] == (col < 4 ? expected : 0));
        }
        frame.data[0] = y[3];
        frame.data[1] = uv[1];
        frame.linesize[0] = -(int)sizeof(y[0]);
        frame.linesize[1] = -(int)sizeof(uv[0]);
    }
    puts("PASS: signed independent input strides, negotiated output stride, zero row padding and exact bytesused");
}

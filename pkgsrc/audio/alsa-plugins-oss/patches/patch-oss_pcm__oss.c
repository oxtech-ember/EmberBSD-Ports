$NetBSD: patch-ac,v 1.1.1.1 2008/12/19 04:03:22 jmcneill Exp $

Keep the BSD ioctl argument and the pkgsrc audio device.

--- oss/pcm_oss.c.orig	2008-10-29 08:42:13.000000000 -0400
+++ oss/pcm_oss.c
@@ -123,7 +123,7 @@ static int oss_drain(snd_pcm_ioplug_t *i
 	snd_pcm_oss_t *oss = io->private_data;
 
 	if (io->stream == SND_PCM_STREAM_PLAYBACK)
-		ioctl(oss->fd, SNDCTL_DSP_SYNC);
+		ioctl(oss->fd, SNDCTL_DSP_SYNC, NULL);
 	return 0;
 }
 
@@ -132,7 +132,7 @@ static int oss_prepare(snd_pcm_ioplug_t 
 	snd_pcm_oss_t *oss = io->private_data;
 	int tmp;
 
-	ioctl(oss->fd, SNDCTL_DSP_RESET);
+	ioctl(oss->fd, SNDCTL_DSP_RESET, NULL);
 
 	tmp = io->channels;
 	if (ioctl(oss->fd, SNDCTL_DSP_CHANNELS, &tmp) < 0) {
@@ -363,7 +363,7 @@ static snd_pcm_ioplug_callback_t oss_cap
 SND_PCM_PLUGIN_DEFINE_FUNC(oss)
 {
 	snd_config_iterator_t i, next;
-	const char *device = "/dev/dsp";
+	const char *device = DEVOSSAUDIO;
 	int err;
 	snd_pcm_oss_t *oss;
 	

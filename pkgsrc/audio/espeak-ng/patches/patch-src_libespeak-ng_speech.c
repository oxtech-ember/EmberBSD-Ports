$NetBSD$

Backport espeak_TextToPhonemesWithTerminator from upstream commit
2108b1e8ae02f49cc909894a1024efdfde6682fd by Jonathan McDowell
(https://github.com/espeak-ng/espeak-ng/commit/2108b1e8ae02f49cc909894a1024efdfde6682fd).
This combined patch also preserves the existing EmberBSD speech.c hunk
that flushes audio before stopping the FIFO.

--- src/libespeak-ng/speech.c.orig
+++ src/libespeak-ng/speech.c
@@ -850,7 +850,7 @@
 		f_trans = stderr;
 }
 
-ESPEAK_API const char *espeak_TextToPhonemes(const void **textptr, int textmode, int phonememode)
+ESPEAK_API const char* espeak_TextToPhonemesWithTerminator(const void** textptr, int textmode, int phonememode, int* terminator)
 {
 	/* phoneme_mode
 	    bit 1:   0=eSpeak's ascii phoneme names, 1= International Phonetic Alphabet (as UTF-8 characters).
@@ -864,25 +864,30 @@
 	if (text_decoder_decode_string_multibyte(p_decoder, *textptr, translator->encoding, textmode) != ENS_OK)
 		return NULL;
 
-	TranslateClause(translator, NULL, NULL);
+	TranslateClauseWithTerminator(translator, NULL, NULL, terminator);
 	*textptr = text_decoder_get_buffer(p_decoder);
 
 	return GetTranslatedPhonemeString(phonememode);
 }
 
-ESPEAK_NG_API espeak_ng_STATUS espeak_ng_Cancel(void)
+ESPEAK_API const char *espeak_TextToPhonemes(const void **textptr, int textmode, int phonememode)
 {
-#if USE_ASYNC
-	fifo_stop();
-	event_clear_all();
-#endif
+	return espeak_TextToPhonemesWithTerminator(textptr, textmode, phonememode, NULL);
+}
 
+ESPEAK_NG_API espeak_ng_STATUS espeak_ng_Cancel(void)
+{
 #if USE_LIBPCAUDIO
 	if ((my_mode & ENOUTPUT_MODE_SPEAK_AUDIO) == ENOUTPUT_MODE_SPEAK_AUDIO)
 		audio_object_flush(my_audio);
 #endif
 	embedded_value[EMBED_T] = 0; // reset echo for pronunciation announcements
 
+#if USE_ASYNC
+	fifo_stop();
+	event_clear_all();
+#endif
+
 	for (int i = 0; i < N_SPEECH_PARAM; i++)
 		SetParameter(i, saved_parameters[i], 0);
 

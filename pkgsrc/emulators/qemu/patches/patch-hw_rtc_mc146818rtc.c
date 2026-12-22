$NetBSD: patch-hw_rtc_mc146818rtc.c,v 1.1 2020/10/04 20:39:25 thorpej Exp $

Start the periodic timer as soon as the device is realized.
Upstream updates the periodic flag when IRQ delivery is disabled.

--- hw/rtc/mc146818rtc.c.orig
+++ hw/rtc/mc146818rtc.c
@@ -933,6 +933,7 @@
     }
 
     s->periodic_timer = timer_new_ns(rtc_clock, rtc_periodic_timer, s);
+    periodic_timer_update(s, qemu_clock_get_ns(rtc_clock), 0, true);
     s->update_timer = timer_new_ns(rtc_clock, rtc_update_timer, s);
     check_update_timer(s);
 

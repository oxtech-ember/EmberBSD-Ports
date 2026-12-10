$NetBSD$

Compile the link-layer EAPOL filter without an IP netmask.
The filter matches only Ethernet and VLAN fields. It also works before
the interface has an IP address. This removes a call with an unused
result, which libpcap 1.11.1 marks with warn_unused_result.

--- src/l2_packet/l2_packet_freebsd.c.orig
+++ src/l2_packet/l2_packet_freebsd.c
@@ -113,11 +113,9 @@
 static int l2_packet_init_libpcap(struct l2_packet_data *l2,
 				  unsigned short protocol)
 {
-	bpf_u_int32 pcap_maskp, pcap_netp;
 	char pcap_filter[200], pcap_err[PCAP_ERRBUF_SIZE];
 	struct bpf_program pcap_fp;
 
-	pcap_lookupnet(l2->ifname, &pcap_netp, &pcap_maskp, pcap_err);
 	l2->pcap = pcap_open_live(l2->ifname, 2500, 0, 10, pcap_err);
 	if (l2->pcap == NULL) {
 		fprintf(stderr, "pcap_open_live: %s\n", pcap_err);
@@ -137,7 +135,8 @@
 		    MAC2STR(l2->own_addr), /* do not receive own packets */
 		    MAC2STR(l2->own_addr), MAC2STR(pae_group_addr),
 		    protocol, protocol);
-	if (pcap_compile(l2->pcap, &pcap_fp, pcap_filter, 1, pcap_netp) < 0) {
+	if (pcap_compile(l2->pcap, &pcap_fp, pcap_filter, 1,
+			 PCAP_NETMASK_UNKNOWN) < 0) {
 		fprintf(stderr, "pcap_compile: %s\n", pcap_geterr(l2->pcap));
 		return -1;
 	}

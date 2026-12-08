$NetBSD$

Use the Heimdal realm error and address its reply data as bytes.

--- winpr/libwinpr/sspi/Kerberos/kerberos.c.orig
+++ winpr/libwinpr/sspi/Kerberos/kerberos.c
@@ -253,7 +253,7 @@
 
 			memcpy(reply->data, data, len);
 			if (len < reply->length)
-				reply->data[len] = '\0';
+				((char*)reply->data)[len] = '\0';
 			reply->length = (UINT32)len;
 		}
 	}
@@ -392,7 +392,11 @@
 	{
 		case KRB5_REALM_UNKNOWN:
 		case KRB5_KDC_UNREACH:
+#ifdef WITH_KRB5_HEIMDAL
+		case KRB5_KDC_ERR_WRONG_REALM:
+#else
 		case KRB5KDC_ERR_WRONG_REALM:
+#endif
 			return TRUE;
 		default:
 			return FALSE;

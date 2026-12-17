$NetBSD$

Set the optional folder properties for EWS 0.2.

--- a/ews/src/client.rs
+++ b/ews/src/client.rs
@@ -272,6 +272,7 @@
             let op = SyncFolderHierarchy {
                 folder_shape: FolderShape {
                     base_shape: BaseShape::Default,
+                    additional_properties: None,
                 },
                 sync_folder_id: None,
                 sync_state: state.clone(),
@@ -575,7 +576,7 @@
         self.delete(&[id.to_owned()], true).await
     }
 
-    /// One page of item ids in a folder, newest first. `ews` 0.1.2's FindItem has no
+    /// One page of item ids in a folder, newest first. `ews` 0.2.0's FindItem still has no
     /// restriction or QueryString, so this one request is written by hand.
     pub async fn list(&self, what: &Listing<'_>) -> Result<HitsPage, EwsError> {
         let mut conditions = String::new();
@@ -620,6 +621,7 @@
         let op = GetFolder {
             folder_shape: FolderShape {
                 base_shape: BaseShape::IdOnly,
+                additional_properties: None,
             },
             folder_ids: names
                 .iter()

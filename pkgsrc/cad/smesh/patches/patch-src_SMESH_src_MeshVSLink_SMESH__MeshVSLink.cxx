$NetBSD$

Implement the OCCT 8 MeshVS data-source signatures.

--- src/SMESH/src/MeshVSLink/SMESH_MeshVSLink.cxx.orig
+++ src/SMESH/src/MeshVSLink/SMESH_MeshVSLink.cxx
@@ -207,5 +207,5 @@
 Standard_Boolean SMESH_MeshVSLink::GetGeom
    ( const Standard_Integer ID, const Standard_Boolean IsElement,
-	TColStd_Array1OfReal& Coords, Standard_Integer& NbNodes,
+	NCollection_Array1<double>& Coords, Standard_Integer& NbNodes,
 	MeshVS_EntityType& Type ) const
 {
@@ -250,5 +250,5 @@
 Standard_Boolean  SMESH_MeshVSLink::Get3DGeom
    ( const Standard_Integer ID, Standard_Integer& NbNodes,
-	 Handle(MeshVS_HArray1OfSequenceOfInteger)& Data) const
+	 occ::handle<NCollection_HArray1<NCollection_Sequence<int>>>& Data) const
 {
   //check validity of element
@@ -265,8 +265,8 @@
   int NbFaces = aTool.NbFaces();
   if (Data.IsNull())
-	Data = new MeshVS_HArray1OfSequenceOfInteger(1, NbFaces);
+	Data = new NCollection_HArray1<NCollection_Sequence<int>>(1, NbFaces);
   else if (Data->Length() != NbFaces) {
 	Data.Nullify();
-	Data = new MeshVS_HArray1OfSequenceOfInteger(1, NbFaces);
+	Data = new NCollection_HArray1<NCollection_Sequence<int>>(1, NbFaces);
   }
   //iterate the faces and their nodes and add them to Data

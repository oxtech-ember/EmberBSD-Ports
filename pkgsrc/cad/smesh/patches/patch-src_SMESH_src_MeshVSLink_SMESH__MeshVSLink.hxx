$NetBSD$

Implement the OCCT 8 MeshVS data-source signatures.

--- src/SMESH/src/MeshVSLink/SMESH_MeshVSLink.hxx.orig
+++ src/SMESH/src/MeshVSLink/SMESH_MeshVSLink.hxx
@@ -39,4 +39,7 @@
 #include <Standard_Real.hxx>
 #include <Standard_Version.hxx>
+#include <NCollection_Array1.hxx>
+#include <NCollection_HArray1.hxx>
+#include <NCollection_Sequence.hxx>

 #include <SMESH_Mesh.hxx>
@@ -78,7 +81,7 @@
 	//! with nodes order is the same as in wire bounding the face or link. NbNodes is number of nodes of element. <br>
 	//! It is recommended to return 1 for node. Type is an element type. <br>
-	SMESH_EXPORT   Standard_Boolean GetGeom(const Standard_Integer ID,const Standard_Boolean IsElement,TColStd_Array1OfReal& Coords,Standard_Integer& NbNodes,MeshVS_EntityType& Type) const override;
+	SMESH_EXPORT   Standard_Boolean GetGeom(const Standard_Integer ID,const Standard_Boolean IsElement,NCollection_Array1<double>& Coords,Standard_Integer& NbNodes,MeshVS_EntityType& Type) const override;

-	SMESH_EXPORT   Standard_Boolean Get3DGeom(const Standard_Integer ID,Standard_Integer& NbNodes,Handle(MeshVS_HArray1OfSequenceOfInteger)& Data) const override;
+	SMESH_EXPORT   Standard_Boolean Get3DGeom(const Standard_Integer ID,Standard_Integer& NbNodes,occ::handle<NCollection_HArray1<NCollection_Sequence<int>>>& Data) const override;

 	//! This method is similar to GetGeom, but returns only element or node type. This method is provided for <br>

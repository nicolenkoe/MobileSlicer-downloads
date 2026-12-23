package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.zip.*;

/** Multi-object 3MF so copies stay separate and can be skipped during print. */
final class Mono3mf {
 static void write(File file,ModelScene scene)throws Exception{
  if(scene==null||scene.lengths.length<1)throw new IOException("Нет объектов для нарезки");
  try(ZipOutputStream z=new ZipOutputStream(new BufferedOutputStream(new FileOutputStream(file)))){
   Colored3mf.entry(z,"[Content_Types].xml","<?xml version=\"1.0\" encoding=\"UTF-8\"?><Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"model\" ContentType=\"application/vnd.ms-package.3dmanufacturing-3dmodel+xml\"/></Types>");
   Colored3mf.entry(z,"_rels/.rels","<?xml version=\"1.0\" encoding=\"UTF-8\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Target=\"/3D/3dmodel.model\" Id=\"rel0\" Type=\"http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel\"/></Relationships>");
   z.putNextEntry(new ZipEntry("3D/3dmodel.model"));
   Writer w=new BufferedWriter(new OutputStreamWriter(z,"UTF-8"),65536);
   w.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?><model unit=\"millimeter\" xmlns=\"http://schemas.microsoft.com/3dmanufacturing/core/2015/02\"><resources>");
   ModelScene.Bounds whole=new ModelScene.Bounds(scene.mesh,0,scene.mesh.length);double zShift=-whole.mid[2]+whole.size[2]/2;int offset=0;
   for(int obj=0;obj<scene.lengths.length;obj++){
    int end=offset+scene.lengths[obj];
    w.write("<object id=\""+(obj+1)+"\" type=\"model\" name=\"Object "+(obj+1)+"\"><mesh><vertices>");
    HashMap<Colored3mf.Vertex,Integer> unique=new HashMap<>();int[] vertexIndices=new int[scene.lengths[obj]/3];int at=0;
    for(int i=offset;i<end;i+=3){
     float x=scene.mesh[i],y=scene.mesh[i+1],zz=scene.mesh[i+2];
     if(!Float.isFinite(x)||!Float.isFinite(y)||!Float.isFinite(zz))throw new IOException("Некорректная вершина");
     Colored3mf.Vertex key=new Colored3mf.Vertex(x,y,zz);Integer index=unique.get(key);
     if(index==null){index=unique.size();if(index>=500000)throw new IOException("Слишком много вершин в одном объекте");unique.put(key,index);w.write("<vertex x=\""+(x+scene.x)+"\" y=\""+(y+scene.y)+"\" z=\""+(zz+zShift)+"\"/>");}
     vertexIndices[at++]=index;
    }
    w.write("</vertices><triangles>");
    for(int i=0;i<vertexIndices.length;i+=3)w.write("<triangle v1=\""+vertexIndices[i]+"\" v2=\""+vertexIndices[i+1]+"\" v3=\""+vertexIndices[i+2]+"\"/>");
    w.write("</triangles></mesh></object>");
    offset=end;
   }
   w.write("</resources><build>");
   for(int i=0;i<scene.lengths.length;i++)w.write("<item objectid=\""+(i+1)+"\"/>");
   w.write("</build></model>");
   w.flush();z.closeEntry();
  }
 }
}

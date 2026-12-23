package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.zip.*;
public class SceneImportTest {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
 float[] a={0,0,0,2,0,0,0,3,1,0,0,0,0,3,1,0,0,2};
 float[] b=a.clone();for(int i=0;i<b.length;i+=3)b[i]+=10;
 ModelScene s=new ModelScene(a,null,0,0), t=new ModelScene(b,null,0,0);
 ModelScene joined=SceneTools.append(s,t);check(joined.lengths.length==2,"append ranges");check(joined.bounds(1).mid[0]-joined.bounds(0).mid[0]>5,"append gap");
 float[] disconnected=new float[a.length+b.length];System.arraycopy(a,0,disconnected,0,a.length);System.arraycopy(b,0,disconnected,a.length,b.length);
 ModelScene separated=SceneTools.split(new ModelScene(disconnected,null,0,0),0);check(separated.lengths.length==2&&separated.lengths[0]==a.length,"split shells");
 ModelScene mirror=SceneTools.mirror(s,new int[]{0},0);check(mirror.lengths.length==1&&Math.abs(mirror.bounds(0).size[0]-2)<.001,"mirror dimensions");
 File f=File.createTempFile("multi",".3mf");try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(f))){z.putNextEntry(new ZipEntry("3D/3dmodel.model"));z.write(("<model unit=\"millimeter\" xmlns=\"http://schemas.microsoft.com/3dmanufacturing/core/2015/02\"><resources><object id=\"1\"><mesh><vertices><vertex x=\"0\" y=\"0\" z=\"0\"/><vertex x=\"1\" y=\"0\" z=\"0\"/><vertex x=\"0\" y=\"1\" z=\"1\"/></vertices><triangles><triangle v1=\"0\" v2=\"1\" v3=\"2\"/></triangles></mesh></object></resources><build><item objectid=\"1\"/><item objectid=\"1\" transform=\"1 0 0 0 1 0 0 0 1 10 0 0\"/></build></model>").getBytes("UTF-8"));z.closeEntry();}
 ModelScene imported=ThreeMfMesh.readScene(f);f.delete();check(imported.lengths.length==2&&imported.mesh.length==18,"3MF build items");check(Math.abs(imported.bounds(1).mid[0]-imported.bounds(0).mid[0]-10)<.001,"3MF transform");
 File c=File.createTempFile("colored-components",".3mf");try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(c))){z.putNextEntry(new ZipEntry("3D/3dmodel.model"));String mesh="<mesh><vertices><vertex x='0' y='0' z='0'/><vertex x='1' y='0' z='0'/><vertex x='0' y='1' z='1'/></vertices><triangles><triangle v1='0' v2='1' v3='2'/></triangles></mesh>";z.write(("<model xmlns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'><resources><basematerials id='1'><base name='Black' displaycolor='#181818FF'/><base name='White' displaycolor='#FFFFFFFF'/></basematerials><object id='2' pid='1' pindex='0'>"+mesh+"</object><object id='3' pid='1' pindex='1'>"+mesh+"</object><object id='4'><components><component objectid='2'/><component objectid='3' transform='1 0 0 0 1 0 0 0 1 10 0 0'/></components></object></resources><build><item objectid='4'/></build></model>").getBytes("UTF-8"));z.closeEntry();}ThreeMfMesh.Imported ci=ThreeMfMesh.readImport(c);c.delete();check(ci.scene.lengths.length==2&&"181818".equals(ci.colors[0])&&"FFFFFF".equals(ci.colors[1]),"color component import");check(Math.abs(ci.scene.bounds(1).mid[0]-ci.scene.bounds(0).mid[0]-10)<.001,"component transforms");
 System.out.println("Append, connected shells, mirror and 3MF build objects PASS");
 }
}

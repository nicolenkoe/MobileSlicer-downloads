package ru.mobile.slicer;
public class PrinterDiscoveryTest {
 public static void main(String[] args){
  String[][] cases={{"N2S","Bambu Lab A1"},{"N1","Bambu Lab A1 mini"},{"O1C2","Bambu Lab H2C"},{"C12","Bambu Lab P1S"},{"a1 mini","Bambu Lab A1 mini"},{"Bambu Lab H2D Pro","Bambu Lab H2D Pro"},{"A1 fake",""},{"",""},{"unknown",""}};
  for(String[] c:cases)if(!PrinterDiscovery.canonicalModel(c[0]).equals(c[1]))throw new AssertionError(c[0]);
  PrinterDiscovery.Found p=PrinterDiscovery.parse("NOTIFY * HTTP/1.1\r\nNT: urn:bambulab-com:device:3dprinter:1\r\nDevModel.bambu.com: N2S\r\nUSN: TEST1234\r\n","192.168.23.5");
  if(p==null||!"Bambu Lab A1".equals(PrinterDiscovery.canonicalModel(p.model)))throw new AssertionError("discovery parsing");
  if(!PrinterDiscovery.sameSerial("ABC123","abc123")||PrinterDiscovery.sameSerial("","ABC123")||!PrinterDiscovery.conflictingSerial("ABC123","XYZ456")||PrinterDiscovery.conflictingSerial("","XYZ456"))throw new AssertionError("serial identity");
  System.out.println("Discovery model resolution and identity passed");
 }
}

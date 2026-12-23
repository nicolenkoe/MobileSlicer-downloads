package ru.mobile.slicer;
/** UI length/speed conversion only. Canonical model dimensions and slice settings stay mm/mm/s. */
final class DisplayUnits {
 static final double MM_PER_INCH=25.4;
 static boolean isLength(String key){if(key.startsWith("preset:"))key=key.substring(key.lastIndexOf(':')+1);switch(key){case "layer":case "skirtDistance":case "brimWidth":case "brimGap":case "supportGap":case "supportXY":case "speed":case "innerSpeed":case "fillSpeed":case "firstSpeed":return true;default:return false;}}
 static boolean draftLength(String mode,int index){return "scale".equals(mode)||"move".equals(mode)||"copy".equals(mode)&&index==2;}
 static double fromMm(double mm,boolean inches){return inches?mm/MM_PER_INCH:mm;}
 static double toMm(double shown,boolean inches){return inches?shown*MM_PER_INCH:shown;}
 static String format(double mm,boolean inches){return java.math.BigDecimal.valueOf(fromMm(mm,inches)).setScale(inches?6:3,java.math.RoundingMode.HALF_UP).stripTrailingZeros().toPlainString();}
 static String label(boolean inches){return inches?"in":"мм";}
 static String title(String title,boolean inches){return inches?title.replace("мм/с","in/s").replace("мм","in"):title;}
}

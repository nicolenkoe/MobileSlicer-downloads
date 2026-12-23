package ru.mobile.slicer;
public class UiLanguageTest{
 public static void main(String[]args){if(!"ru".equals(UiLanguage.resolve("system","ru"))||!"en".equals(UiLanguage.resolve("system","de"))||!"en".equals(UiLanguage.resolve("en","ru"))||!"ru".equals(UiLanguage.resolve("ru","en")))throw new AssertionError("Locale preference");System.out.println("System UI language and explicit override PASS");}
}

package ru.mobile.slicer;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;
import java.security.cert.*;
import javax.net.ssl.*;
import org.eclipse.paho.client.mqttv3.*;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.json.*;

/** Editing of explicitly selected, non-RFID H2C spools through the authenticated LAN connection. */
final class AmsEditor {
    static final String[] TYPES={"PLA","PETG","ABS","ASA"};
    static final String[] COLORS={"FFFFFF","202020","9CA3AF","E64A45","FFC928","36B96A","2878D9","A46DD7","F58A32","A87953"};
    static final String[] COLOR_NAMES={"Белый","Чёрный","Серый","Красный","Жёлтый","Зелёный","Синий","Фиолетовый","Оранжевый","Коричневый"};
    static final String[][] PRESETS={
        {"GFL99","GFSL99_21","190","240"},
        {"GFG99","GFSG99_19","220","270"},
        {"GFB99","GFSB99_17","240","280"},
        {"GFB98","GFSB98_18","240","280"}
    };
    static boolean editable(PrinterStatus.Tray t){
        if(!Boolean.TRUE.equals(t.present)||t.rfid||!t.rfidKnown)return false;
        try{int a=Integer.parseInt(t.ams),s=Integer.parseInt(t.slot);return (a>=0&&a<4&&s>=0&&s<4)||(a>=128&&a<144&&s==0);}catch(Exception e){return false;}
    }
    static JSONObject payload(PrinterStatus.Tray t,String material,String rgb,String seq)throws JSONException {
        int i=Arrays.asList(TYPES).indexOf(material);
        if(i<0||!rgb.matches("[A-Fa-f0-9]{6}")||!editable(t))throw new IllegalArgumentException("Выберите установленную катушку без RFID и допустимый материал");
        String[] preset=PRESETS[i];int ams=Integer.parseInt(t.ams),slot=Integer.parseInt(t.slot);
        return new JSONObject().put("print",new JSONObject().put("command","ams_filament_setting").put("sequence_id",seq)
            .put("ams_id",ams).put("slot_id",slot).put("tray_id",slot)
            .put("tray_info_idx",preset[0]).put("setting_id",preset[1]).put("tray_type",material)
            .put("tray_color",rgb.toUpperCase(Locale.ROOT)+"FF").put("nozzle_temp_min",Integer.parseInt(preset[2])).put("nozzle_temp_max",Integer.parseInt(preset[3])));
    }
    static PrinterStatus.Tray find(PrinterStatus st,String ams,String slot){for(PrinterStatus.Tray t:st.trays())if(t.ams.equals(ams)&&t.slot.equals(slot))return t;return null;}
    static boolean matches(PrinterStatus.Tray t,String material,String rgb){return t!=null&&Boolean.TRUE.equals(t.present)&&material.equalsIgnoreCase(t.type)&&t.color.length()>=6&&rgb.equalsIgnoreCase(t.color.substring(0,6));}
    static PrinterStatus update(String ip,String serial,String secret,String pin,PrinterStatus.Tray selected,String material,String rgb)throws Exception {
        // Re-read the device before changing any slot, and never write to an RFID spool.
        PrinterStatus before=PrinterStatus.readForPrint(ip,serial,secret,pin);
        if(!PrintStart.idle(before))throw new IOException("Принтер занят или не готов: "+PrintStart.blockReason(before));
        PrinterStatus.Tray live=find(before,selected.ams,selected.slot);
        if(live==null||!editable(live)||!Objects.equals(live.type,selected.type)||!Objects.equals(live.color,selected.color))throw new IOException("Данные катушки изменились. Обновите AMS и выберите снова.");
        if(matches(live,material,rgb))return before;
        LanTransfer.checkIp(ip);if(!serial.matches("[A-Za-z0-9]{6,40}"))throw new IOException("Некорректный серийный номер");
        SSLContext ssl=SSLContext.getInstance("TLS");ssl.init(null,new TrustManager[]{new X509TrustManager(){
            public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
            public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}
            public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{if(c.length==0||!LanTransfer.fingerprint(c[0]).equals(pin))throw new CertificateException("Сертификат изменился");}catch(Exception e){throw new CertificateException(e);}}
        }},null);
        String base="device/"+serial,topic=base+"/report",seq=Long.toString(System.currentTimeMillis());
        MqttClient client=new MqttClient("ssl://"+ip+":8883","mobile-ams-"+UUID.randomUUID().toString().substring(0,12),new MemoryPersistence());
        MqttConnectOptions o=new MqttConnectOptions();o.setUserName("bblp");o.setPassword(secret.toCharArray());o.setSocketFactory(ssl.getSocketFactory());o.setHttpsHostnameVerificationEnabled(false);o.setCleanSession(true);o.setConnectionTimeout(8);o.setAutomaticReconnect(false);
        CountDownLatch ack=new CountDownLatch(1);final JSONObject[] reply={null};
        client.setCallback(new MqttCallback(){public void connectionLost(Throwable t){ack.countDown();}public void deliveryComplete(IMqttDeliveryToken t){}public void messageArrived(String t,MqttMessage m){if(!topic.equals(t)||m.isRetained()||m.getPayload().length>1024*1024)return;try{JSONObject p=new JSONObject(new String(m.getPayload(),java.nio.charset.StandardCharsets.UTF_8)).optJSONObject("print");if(p!=null&&seq.equals(p.optString("sequence_id"))&&"ams_filament_setting".equals(p.optString("command"))){reply[0]=p;ack.countDown();}}catch(Exception ignored){}}});
        try{client.connect(o);client.subscribe(topic,1);client.publish(base+"/request",payload(live,material,rgb,seq).toString().getBytes(java.nio.charset.StandardCharsets.UTF_8),0,false);ack.await(8,TimeUnit.SECONDS);
            JSONObject r=reply[0];if(r!=null&&("fail".equalsIgnoreCase(r.optString("result"))||"error".equalsIgnoreCase(r.optString("result"))))throw new IOException("Принтер отклонил изменение AMS");
        }finally{try{if(client.isConnected())client.disconnect(500);}catch(Exception ignored){}try{client.close();}catch(Exception ignored){}}
        // Do not claim success until the printer actually reports the changed metadata.
        PrinterStatus after=PrinterStatus.readForAms(ip,serial,secret,pin);
        if(!matches(find(after,selected.ams,selected.slot),material,rgb))throw new IOException("Изменение не подтверждено принтером. Обновите данные AMS; повторно автоматически не отправлялось.");
        return after;
    }
}

package ru.mobile.slicer;

final class Trackball {
    private final double[] m = new double[9];
    Trackball() { reset(); }
    void reset() {
        double c = Math.cos(.65), s = Math.sin(.65);
        double[] initial = {c, -s, 0, s*s, c*s, -c, s*c, c*c, s};
        System.arraycopy(initial, 0, m, 0, 9);
    }
    float component(int row, float x, float y, float z) {
        int i = row * 3;
        return (float)(m[i]*x + m[i+1]*y + m[i+2]*z);
    }
    private static double[] sphere(float x, float y, float w, float h) {
        double r = Math.max(1, Math.min(w,h)*.5);
        double a = (x-w*.5)/r, b = (y-h*.5)/r;
        double d = a*a+b*b;
        if (d > 1) {
            double norm = Math.sqrt(d);
            return new double[]{a/norm,b/norm,0};
        }
        return new double[]{a,b,Math.sqrt(1-d)};
    }
    void drag(float x0, float y0, float x1, float y1, float w, float h) {
        double[] a = sphere(x0,y0,w,h), b = sphere(x1,y1,w,h);
        double x = a[1]*b[2]-a[2]*b[1],
               y = a[2]*b[0]-a[0]*b[2],
               z = a[0]*b[1]-a[1]*b[0];
        double sn = Math.sqrt(x*x+y*y+z*z);
        double cs = Math.max(-1,Math.min(1,a[0]*b[0]+a[1]*b[1]+a[2]*b[2]));
        if (sn < 1e-8) return;
        x/=sn; y/=sn; z/=sn;
        double t=1-cs;
        double[] r={cs+x*x*t, x*y*t-z*sn,x*z*t+y*sn,
                    y*x*t+z*sn,cs+y*y*t,y*z*t-x*sn,
                    z*x*t-y*sn,z*y*t+x*sn,cs+z*z*t};
        double[] next=new double[9];
        for(int i=0;i<3;i++) for(int j=0;j<3;j++)
            for(int k=0;k<3;k++) next[3*i+j]+=r[3*i+k]*m[3*k+j];
        System.arraycopy(next,0,m,0,9);
    }
}

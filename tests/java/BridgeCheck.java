import ij.Chinese;
import ij.ImagePlus;
import ij.io.Opener;
import ij.plugin.LabBridgeExporter;
import ij.process.ByteProcessor;
import ij.process.ColorProcessor;
import ij.process.ShortProcessor;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;

/** Cross-language fixture. Write the actual Java TIFFs for the Python CLI to consume. */
public class BridgeCheck {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    private static void rejects(Path root, ImagePlus... images) throws Exception {
        try {
            LabBridgeExporter.export(root, images);
            throw new AssertionError("Invalid or duplicate export was accepted");
        } catch (IllegalArgumentException expected) {
            // No writes allowed.
        }
    }
    public static void main(String[] args) throws Exception {
        Path parent = Paths.get(args[0]);
        check("测量".equals(Chinese.text("Measure")), "Missing menu translation");
        check("导出到 lab_bridge...".equals(Chinese.text("Export for lab_bridge...")), "Export menu");
        check("My Plugin...".equals(Chinese.text("My Plugin...")), "Unknown labels must survive");
        System.setProperty("imagej.english", "true");
        check("Measure".equals(Chinese.text("Measure")), "English override");
        System.clearProperty("imagej.english");
        int w = 84, h = 64;
        short[] panck = new short[w*h], dapi = new short[w*h];
        byte[] cd8 = new byte[w*h];
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int i = y*w+x;
                panck[i] = (short) (x >= 12 && x < 55 && y >= 8 && y < 48 ? 53001 : 7);
                if ((x-15)*(x-15)+(y-24)*(y-24)<=49 || (x-65)*(x-65)+(y-37)*(y-37)<=36) {
                    dapi[i] = (short) 65535;
                    cd8[i] = (byte) (x < 40 ? 255 : 17);
                }
            }
        }
        ImagePlus a = new ImagePlus("PRIVATE-TITLE", new ShortProcessor(w,h,panck,null));
        ImagePlus b = new ImagePlus("channel-B", new ByteProcessor(w,h,cd8,null));
        ImagePlus c = new ImagePlus("channel-C", new ShortProcessor(w,h,dapi,null));
        a.setProperty("Info", "PRIVATE-METADATA");
        a.setRoi(12,12,4,4);
        rejects(parent,a,b,b);
        rejects(parent,a,b,new ImagePlus("rgb",new ColorProcessor(w,h)));
        rejects(parent,a,b,new ImagePlus("size",new ByteProcessor(9,11)));
        ImagePlus signed = new ImagePlus("signed", new ShortProcessor(w,h));
        signed.getCalibration().setSigned16BitCalibration();
        rejects(parent,a,b,signed);
        rejects(parent,a,b,ij.IJ.createImage("stack","8-bit black",w,h,2));
        rejects(parent,a,b,null);
        check(!Files.exists(parent.resolve("lab_bridge_input")), "Partial output");
        Path result = LabBridgeExporter.export(parent,a,b,c);
        check(a.getRoi() != null && a.getRoi().getBounds().width == 4, "Source ROI changed");
        Path file = result.resolve("panck.tif");
        byte[] first = Files.readAllBytes(file);
        rejects(parent,a,b,c);
        check(Arrays.equals(first,Files.readAllBytes(file)), "Existing output changed");
        for (String name : new String[] {"panck", "cd8", "dapi"}) {
            ImagePlus image = new Opener().openImage(result.resolve(name+".tif").toString());
            check(image.getWidth()==w && image.getHeight()==h, "Plane was cropped");
            check(image.getProperty("Info")==null && image.getRoi()==null, "Copied metadata");
        }
        System.out.println("PASS Java export: 8/16 bit, full frame, no ROI or Info, input validation, no overwrite");
    }
}

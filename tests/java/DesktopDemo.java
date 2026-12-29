import ij.IJ;
import ij.ImageJ;
import ij.io.OpenDialog;
import java.nio.file.Files;
import java.nio.file.Paths;

/** Interactive fixture for the native screenshots. Run from the synthetic demo directory. */
public class DesktopDemo {
    public static void main(String[] args) throws Exception {
        Files.createDirectories(Paths.get("export"));
        ImageJ app = new ImageJ(ImageJ.EMBEDDED);
        for (String role : new String[] {"panck", "cd8", "dapi"})
            IJ.open(Paths.get("lab_bridge_input", role + ".tif").toAbsolutePath().toString());
        OpenDialog.setDefaultDirectory("export");
        app.toFront();
        IJ.showStatus("PanCK  /  CD8  /  DAPI    ·    DEMO-01");
    }
}

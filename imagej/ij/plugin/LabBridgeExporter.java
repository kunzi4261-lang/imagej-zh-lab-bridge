package ij.plugin;

import ij.Chinese;
import ij.IJ;
import ij.ImagePlus;
import ij.WindowManager;
import ij.gui.GenericDialog;
import ij.io.FileInfo;
import ij.io.OpenDialog;
import ij.io.TiffEncoder;
import java.io.BufferedOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;

/** Exchange three raw intensity planes with lab_bridge, without carrying image metadata. */
public final class LabBridgeExporter implements PlugIn {
    private static final String[] ROLES = {"panck", "cd8", "dapi"};

    public void run(String arg) {
        String title = Chinese.text("Export for lab_bridge...");
        int[] ids = WindowManager.getIDList();
        if (ids == null || ids.length < 3) {
            IJ.error(title, Chinese.text("Open three registered grayscale images first."));
            return;
        }
        GenericDialog dialog = new GenericDialog(title);
        dialog.addMessage(Chinese.text("Select three registered 8-bit or 16-bit images. The entire frame is exported."));
        for (String role : ROLES) {
            String found = null;
            for (int id : ids) {
                ImagePlus image = WindowManager.getImage(id);
                if (image != null && image.getTitle().toLowerCase(Locale.ROOT).contains(role)) {
                    found = image.getTitle();
                    break;
                }
            }
            dialog.addImageChoice(role.equals("panck") ? "PanCK" : role.toUpperCase(Locale.ROOT), found);
        }
        String folder = OpenDialog.getDefaultDirectory();
        if (folder == null) folder = System.getProperty("user.home");
        dialog.addDirectoryField("Output folder", folder, 32);
        dialog.addMessage(Chinese.text("A new lab_bridge_input folder will be created here."));
        dialog.showDialog();
        if (dialog.wasCanceled()) return;

        ImagePlus[] images = {dialog.getNextImage(), dialog.getNextImage(), dialog.getNextImage()};
        String output = dialog.getNextString();
        try {
            if (output.trim().isEmpty())
                throw new IllegalArgumentException(Chinese.text("Choose an existing parent folder."));
            Path target = export(Paths.get(output), images);
            String message = Chinese.text("Saved three channels to") + " " + target;
            IJ.showStatus(message);
            if (!IJ.macroRunning()) IJ.showMessage(title, message + "\n\n" +
                Chinese.text("Run this command from the parent folder after installing lab_bridge.") +
                "\nlab-bridge prepare --input-dir lab_bridge_input --pixel-only-mode --fast-watershed --pack-html --output-dir review");
        } catch (IOException | IllegalArgumentException e) {
            IJ.error(title, e.getMessage());
        }
    }

    /** Publish a complete, new input folder only after all three TIFF writes succeed. */
    public static Path export(Path parent, ImagePlus... channels) throws IOException {
        if (!Files.isDirectory(parent))
            throw new IllegalArgumentException(Chinese.text("Choose an existing parent folder."));
        if (channels.length != ROLES.length)
            throw new IllegalArgumentException("Expected PanCK, CD8 and DAPI");
        for (int i = 0; i < channels.length; ++i) {
            ImagePlus image = channels[i];
            if (image == null || image.getStackSize() != 1 ||
                    (image.getType() != ImagePlus.GRAY8 && image.getType() != ImagePlus.GRAY16) ||
                    image.getCalibration().isSigned16Bit())
                throw new IllegalArgumentException(Chinese.text("Use unsigned 8-bit or 16-bit grayscale planes only."));
            if (image.getWidth() != channels[0].getWidth() || image.getHeight() != channels[0].getHeight())
                throw new IllegalArgumentException(Chinese.text("Channel dimensions differ. Register them first."));
            for (int j = 0; j < i; ++j)
                if (channels[j] == image)
                    throw new IllegalArgumentException(Chinese.text("Choose a different image for each channel."));
        }

        Path target = parent.resolve("lab_bridge_input");
        if (Files.exists(target))
            throw new IllegalArgumentException(Chinese.text("lab_bridge_input already exists. Choose another folder."));
        Path stage = Files.createTempDirectory(parent, ".bridge-");
        try {
            for (int i = 0; i < channels.length; ++i) {
                ImagePlus source = channels[i];
                // Avoid saving the source title, calibration, ROI, overlay or TIFF metadata.
                FileInfo info = new FileInfo();
                info.width = source.getWidth();
                info.height = source.getHeight();
                info.fileType = source.getBitDepth() == 8 ? FileInfo.GRAY8 : FileInfo.GRAY16_UNSIGNED;
                Object raw = source.getProcessor().getPixels();
                info.pixels = raw instanceof byte[] ? ((byte[]) raw).clone() : ((short[]) raw).clone();
                Path file = stage.resolve(ROLES[i] + ".tif");
                try (OutputStream stream = new BufferedOutputStream(Files.newOutputStream(file))) {
                    new TiffEncoder(info).write(stream);
                }
            }
            return Files.move(stage, target);
        } finally {
            if (Files.exists(stage)) {
                for (String role : ROLES) Files.deleteIfExists(stage.resolve(role + ".tif"));
                Files.deleteIfExists(stage);
            }
        }
    }
}

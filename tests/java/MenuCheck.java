import ij.Chinese;
import ij.IJ;
import ij.ImageJ;
import ij.ImagePlus;
import ij.Menus;
import ij.measure.Measurements;
import ij.measure.ResultsTable;
import ij.plugin.filter.Analyzer;
import java.awt.EventQueue;
import java.awt.Menu;
import java.awt.MenuBar;
import java.awt.MenuItem;
import java.awt.event.ActionEvent;
import java.util.HashMap;
import java.util.Map;

/** Exercise realized AWT menu items. Use a desktop or xvfb-run, never user data. */
public class MenuCheck {
    private static final Map<String, MenuItem> items = new HashMap<>();
    static void collect(Menu menu) {
        for (int i = 0; i < menu.getItemCount(); ++i) {
            MenuItem item = menu.getItem(i);
            if (item instanceof Menu) collect((Menu) item);
            else if (item instanceof Chinese.Item) items.put(item.getLabel(), item);
        }
    }
    public static void main(String[] args) {
        int status = 1;
        try {
            ImageJ app = new ImageJ(ImageJ.EMBEDDED);
            MenuBar bar = app.getMenuBar();
            for (int i = 0; i < bar.getMenuCount(); i++) collect(bar.getMenu(i));
            for (String key : new String[] {"Measure","Set Measurements...","Open...","Gaussian Blur...",
                    "Subtract Background...", "Export for lab_bridge..."}) {
                MenuItem item = items.get(key);
                if (item == null || !key.equals(item.getActionCommand()) || !Menus.getCommands().containsKey(key))
                    throw new AssertionError("Bad native binding: " + key);
            }
            ImagePlus image = IJ.createImage("Synthetic ROI", "8-bit white", 64, 64, 1);
            image.show();
            image.setRoi(3, 4, 10, 12);
            Analyzer.setMeasurements(Measurements.AREA | Measurements.MEAN);
            MenuItem item = items.get("Measure");
            EventQueue.invokeAndWait(() -> item.dispatchEvent(new ActionEvent(
                    item, ActionEvent.ACTION_PERFORMED, Chinese.text("Measure"))));
            long deadline = System.currentTimeMillis() + 8000;
            ResultsTable rt = Analyzer.getResultsTable();
            while (System.currentTimeMillis() < deadline) {
                if (rt.size()==1 && rt.getColumnIndex("Mean")>=0 && rt.getValue("Mean",0)==255) break;
                Thread.sleep(40);
            }
            if (rt.size()!=1 || rt.getValue("Area",0)!=120 || rt.getValue("Mean",0)!=255)
                throw new AssertionError("Measure did not execute with the original command");
            System.out.println("PASS AWT Measure: Area=120 Mean=255, six command bindings checked");
            status = 0;
        } catch (Throwable t) {
            t.printStackTrace();
        } finally {
            System.exit(status);
        }
    }
}

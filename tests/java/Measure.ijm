// Exercise English macro keys on the localized build. Use an isolated desktop or Xvfb.
setBatchMode(true);
newImage("Synthetic", "8-bit white", 64, 64, 1);
makeRectangle(3, 4, 10, 12);
run("Set Measurements...", "area mean redirect=None decimal=3");
run("Measure");
File.saveString("area="+getResult("Area", 0)+"\nmean="+getResult("Mean", 0)+"\n", getArgument());
close();

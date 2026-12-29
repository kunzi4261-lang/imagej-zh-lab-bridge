package ij;
import java.awt.*;
import java.util.HashMap;
import java.util.Map;

/** Display-only Chinese labels. Command names and macro keys remain English. */
public final class Chinese {
    private static final Map<String, String> TEXT = new HashMap<>();

    private Chinese() {}

    static {
        TEXT.put("File", "文件");
        TEXT.put("Edit", "编辑");
        TEXT.put("Image", "图像");
        TEXT.put("Process", "处理");
        TEXT.put("Analyze", "分析");
        TEXT.put("Plugins", "插件");
        TEXT.put("Window", "窗口");
        TEXT.put("Help", "帮助");
        TEXT.put("New", "新建");
        TEXT.put("Open", "打开");
        TEXT.put("Open Next", "打开下一张");
        TEXT.put("Open Recent", "最近打开");
        TEXT.put("Open Samples", "示例图像");
        TEXT.put("Import", "导入");
        TEXT.put("Save", "保存");
        TEXT.put("Save As", "另存为");
        TEXT.put("Revert", "恢复原图");
        TEXT.put("Close", "关闭");
        TEXT.put("Close All", "全部关闭");
        TEXT.put("Quit", "退出");
        TEXT.put("Print", "打印");
        TEXT.put("Page Setup", "页面设置");
        TEXT.put("Show Folder", "打开文件夹");
        TEXT.put("Undo", "撤销");
        TEXT.put("Cut", "剪切");
        TEXT.put("Copy", "复制");
        TEXT.put("Copy to System", "复制到系统剪贴板");
        TEXT.put("Paste", "粘贴");
        TEXT.put("Paste Control", "粘贴设置");
        TEXT.put("Clear", "清除");
        TEXT.put("Clear Outside", "清除选区外");
        TEXT.put("Fill", "填充");
        TEXT.put("Draw", "描边");
        TEXT.put("Invert", "反相");
        TEXT.put("Selection", "选区");
        TEXT.put("Options", "选项");
        TEXT.put("Type", "类型");
        TEXT.put("Adjust", "调整");
        TEXT.put("Show Info", "显示信息");
        TEXT.put("Properties", "属性");
        TEXT.put("Color", "颜色");
        TEXT.put("Stacks", "图像堆栈");
        TEXT.put("Hyperstacks", "多维堆栈");
        TEXT.put("Crop", "裁剪");
        TEXT.put("Duplicate", "复制图像");
        TEXT.put("Rename", "重命名");
        TEXT.put("Scale", "缩放");
        TEXT.put("Transform", "变换");
        TEXT.put("Zoom", "缩放视图");
        TEXT.put("Overlay", "叠加层");
        TEXT.put("Lookup Tables", "颜色查找表");
        TEXT.put("Brightness/Contrast", "亮度/对比度");
        TEXT.put("Window/Level", "窗宽/窗位");
        TEXT.put("Color Balance", "色彩平衡");
        TEXT.put("Threshold", "阈值");
        TEXT.put("Size", "尺寸");
        TEXT.put("Canvas Size", "画布大小");
        TEXT.put("Smooth", "平滑");
        TEXT.put("Sharpen", "锐化");
        TEXT.put("Find Edges", "查找边缘");
        TEXT.put("Find Maxima", "查找极大值");
        TEXT.put("Enhance Contrast", "增强对比度");
        TEXT.put("Noise", "噪声");
        TEXT.put("Shadows", "阴影");
        TEXT.put("Binary", "二值处理");
        TEXT.put("Math", "数学运算");
        TEXT.put("Filters", "滤波器");
        TEXT.put("Batch", "批处理");
        TEXT.put("Image Calculator", "图像计算器");
        TEXT.put("Subtract Background", "扣除背景");
        TEXT.put("Repeat Command", "重复上次命令");
        TEXT.put("Measure", "测量");
        TEXT.put("Analyze Particles", "分析颗粒");
        TEXT.put("Summarize", "汇总");
        TEXT.put("Distribution", "分布");
        TEXT.put("Label", "标记");
        TEXT.put("Clear Results", "清空结果");
        TEXT.put("Set Measurements", "设置测量项");
        TEXT.put("Set Scale", "设置比例尺");
        TEXT.put("Calibrate", "校准");
        TEXT.put("Histogram", "直方图");
        TEXT.put("Plot Profile", "灰度剖面图");
        TEXT.put("Surface Plot", "表面图");
        TEXT.put("Gels", "凝胶分析");
        TEXT.put("Tools", "工具");
        TEXT.put("Show All", "显示全部");
        TEXT.put("Cascade", "层叠排列");
        TEXT.put("Tile", "平铺排列");
        TEXT.put("Examples", "示例");
        TEXT.put("About Plugins", "关于插件");
        TEXT.put("About ImageJ", "关于 ImageJ");
        TEXT.put("ImageJ Website", "ImageJ 网站");
        TEXT.put("Update ImageJ", "更新 ImageJ");
        TEXT.put("Refresh Menus", "刷新菜单");
        TEXT.put("Release Notes", "版本说明");
        TEXT.put("Image Sequence", "图像序列");
        TEXT.put("Text Image", "文本图像");
        TEXT.put("Results", "结果");
        TEXT.put("Text", "文本");
        TEXT.put("Image to Stack", "图像转堆栈");
        TEXT.put("Stack to Images", "堆栈转图像");
        TEXT.put("Make Montage", "制作拼图");
        TEXT.put("Z Project", "Z 轴投影");
        TEXT.put("Reslice", "重新切片");
        TEXT.put("Rotate", "旋转");
        TEXT.put("Flip Horizontally", "水平翻转");
        TEXT.put("Flip Vertically", "垂直翻转");
        TEXT.put("Rotate 90 Degrees Right", "顺时针旋转90度");
        TEXT.put("Rotate 90 Degrees Left", "逆时针旋转90度");
        TEXT.put("Gaussian Blur", "高斯模糊");
        TEXT.put("Median", "中值");
        TEXT.put("Mean", "均值滤波");
        TEXT.put("Minimum", "最小值");
        TEXT.put("Maximum", "最大值");
        TEXT.put("Variance", "方差");
        TEXT.put("Unsharp Mask", "反锐化掩膜");
        TEXT.put("Despeckle", "去除斑点");
        TEXT.put("Remove Outliers", "去除离群点");
        TEXT.put("Make Binary", "转为二值图");
        TEXT.put("Convert to Mask", "转为掩膜");
        TEXT.put("Erode", "腐蚀");
        TEXT.put("Dilate", "膨胀");
        TEXT.put("Open-", "开运算");
        TEXT.put("Close-", "闭运算");
        TEXT.put("Outline", "轮廓");
        TEXT.put("Fill Holes", "填充孔洞");
        TEXT.put("Skeletonize", "骨架化");
        TEXT.put("Watershed", "分水岭");
        TEXT.put("Distance Map", "距离变换");
        TEXT.put("Invert LUT", "反转查找表");
        TEXT.put("Select All", "全选");
        TEXT.put("Select None", "取消选择");
        TEXT.put("Restore Selection", "恢复选区");
        TEXT.put("Add to Manager", "添加到 ROI 管理器");
        TEXT.put("ROI Manager", "ROI 管理器");
        TEXT.put("Scale Bar", "比例尺");
        TEXT.put("Calibration Bar", "校准条");
        TEXT.put("Merge Channels", "合并通道");
        TEXT.put("Split Channels", "拆分通道");
        TEXT.put("Channels Tool", "通道工具");
        TEXT.put("8-bit", "8 位灰度");
        TEXT.put("16-bit", "16 位灰度");
        TEXT.put("32-bit", "32 位浮点");
        TEXT.put("RGB Color", "RGB 彩色");
        TEXT.put("RGB Stack", "RGB 堆栈");
        TEXT.put("HSB Stack", "HSB 堆栈");
        TEXT.put("OK", "确定");
        TEXT.put("Cancel", "取消");
        TEXT.put("Yes", "是");
        TEXT.put("No", "否");
        TEXT.put("Preview", "预览");
        TEXT.put("Reset", "重置");
        TEXT.put("Apply", "应用");
        TEXT.put("Auto", "自动");
        TEXT.put("Width", "宽度");
        TEXT.put("Height", "高度");
        TEXT.put("Depth", "深度");
        TEXT.put("Slices", "切片数");
        TEXT.put("Name", "名称");
        TEXT.put("Title", "标题");
        TEXT.put("Number", "数量");
        TEXT.put("Count", "计数");
        TEXT.put("Radius", "半径");
        TEXT.put("Sigma (Radius)", "标准差（半径）");
        TEXT.put("Rolling ball radius", "滚动球半径");
        TEXT.put("Light background", "浅色背景");
        TEXT.put("Sliding paraboloid", "滑动抛物面");
        TEXT.put("Disable smoothing", "禁用平滑");
        TEXT.put("Create background (don't subtract)", "生成背景（不扣除）");
        TEXT.put("Saturated pixels", "饱和像素");
        TEXT.put("Normalize", "归一化");
        TEXT.put("Equalize histogram", "直方图均衡化");
        TEXT.put("Stack histogram", "使用堆栈直方图");
        TEXT.put("Process all slices", "处理所有切片");
        TEXT.put("Area", "面积");
        TEXT.put("Mean gray value", "平均灰度");
        TEXT.put("Standard deviation", "标准差");
        TEXT.put("Min & max gray value", "最小和最大灰度");
        TEXT.put("Centroid", "质心");
        TEXT.put("Center of mass", "灰度重心");
        TEXT.put("Perimeter", "周长");
        TEXT.put("Bounding rectangle", "外接矩形");
        TEXT.put("Fit ellipse", "拟合椭圆");
        TEXT.put("Shape descriptors", "形状描述参数");
        TEXT.put("Integrated density", "积分密度");
        TEXT.put("Skewness", "偏度");
        TEXT.put("Kurtosis", "峰度");
        TEXT.put("Area fraction", "面积百分比");
        TEXT.put("Limit to threshold", "仅测量阈值范围");
        TEXT.put("Display label", "显示标签");
        TEXT.put("Display results", "显示结果");
        TEXT.put("Clear results", "清空结果");
        TEXT.put("Exclude on edges", "排除边缘颗粒");
        TEXT.put("Include holes", "包含孔洞");
        TEXT.put("Circularity", "圆度");
        TEXT.put("Show", "显示");
        TEXT.put("Distance in pixels", "像素距离");
        TEXT.put("Known distance", "实际距离");
        TEXT.put("Pixel aspect ratio", "像素宽高比");
        TEXT.put("Unit of length", "长度单位");
        TEXT.put("Global", "全局");
        TEXT.put("Decimal places", "小数位数");
        TEXT.put("Redirect to", "重定向至");
        TEXT.put("None", "无");
        TEXT.put("Black background", "黑色背景");
        TEXT.put("Export for lab_bridge", "导出到 lab_bridge");
        TEXT.put("Modal gray value", "灰度众数");
        TEXT.put("Feret's diameter", "费雷特直径");
        TEXT.put("Stack position", "堆栈位置");
        TEXT.put("Invert Y coordinates", "反转 Y 坐标");
        TEXT.put("Scientific notation", "科学计数法");
        TEXT.put("Add to overlay", "添加到叠加层");
        TEXT.put("NaN empty cells", "空值显示为 NaN");
        TEXT.put("Decimal places (0-9)", "小数位数（0–9）");
        TEXT.put("Output folder", "输出目录");
        TEXT.put("Browse", "浏览");
        TEXT.put("Macros", "宏");
        TEXT.put("Utilities", "实用工具");
        TEXT.put("Shortcuts", "快捷键");
        TEXT.put("Install", "安装");
        TEXT.put("Compile and Run", "编译并运行");
        TEXT.put("Find Commands", "查找命令");
        TEXT.put("Record", "录制");
        TEXT.put("Main Window [enter]", "主窗口 [Enter]");
        TEXT.put("Put Behind [tab]", "置于底层 [Tab]");
        TEXT.put("(alt or long click to switch)", "（Alt 或长按切换）");
        TEXT.put("(alt or long click to switch; double click to configure)", "（Alt 或长按切换，双击设置）");
        TEXT.put("Rectangle, *rounded rect* or rotated rect", "矩形、*圆角矩形* 或旋转矩形");
        TEXT.put("Rectangle, rounded rect or *rotated rect*", "矩形、圆角矩形或 *旋转矩形*");
        TEXT.put("*Rectangle*, rounded rect or rotated rect", "*矩形*、圆角矩形或旋转矩形");
        TEXT.put("Oval, elliptical or *brush* selections", "椭圆、旋转椭圆或 *画笔* 选区");
        TEXT.put("Oval, *elliptical* or brush selections", "椭圆、*旋转椭圆* 或画笔选区");
        TEXT.put("*Oval*, elliptical or brush selections", "*椭圆*、旋转椭圆或画笔选区");
        TEXT.put("Polygon selections", "多边形选区");
        TEXT.put("Freehand selections", "自由手绘选区");
        TEXT.put("Straight, segmented or freehand lines, or *arrows*", "直线、折线、手绘线或 *箭头*");
        TEXT.put("*Straight*, segmented or freehand lines, or arrows", "*直线*、折线、手绘线或箭头");
        TEXT.put("Straight, *segmented* or freehand lines, or arrows", "直线、*折线*、手绘线或箭头");
        TEXT.put("Straight, segmented or *freehand* lines, or arrows", "直线、折线、*手绘线* 或箭头");
        TEXT.put("*Multi-point* or point", "*多点* 或单点");
        TEXT.put("*Point* or multi-point", "*单点* 或多点");
        TEXT.put("Wand (tracing) tool", "魔棒（自动描边）工具");
        TEXT.put("Text tool (double-click to configure)", "文字工具（双击设置）");
        TEXT.put("Magnifying glass (or \"+\" and \"-\" keys; alt or long click for menu)", "放大镜（+ 或 − 键缩放，Alt 或长按打开菜单）");
        TEXT.put("Scrolling tool (or press space bar and drag)", "平移工具（也可按住空格拖动）");
        TEXT.put("Color picker", "取色器 ");
        TEXT.put("(alt or long click for menu)", "（Alt 或长按打开菜单）");
        TEXT.put("Angle tool", "角度测量工具");
        TEXT.put("Open three registered grayscale images first.", "请先打开三张已配准的单通道灰度图。");
        TEXT.put("Select three registered 8-bit or 16-bit images. The entire frame is exported.", "选择三张已配准的 8 位或 16 位灰度图。将导出完整视野。");
        TEXT.put("A new lab_bridge_input folder will be created here.", "将在所选目录下新建 lab_bridge_input 文件夹。");
        TEXT.put("Choose an existing parent folder.", "请选择一个已有的父目录。");
        TEXT.put("Saved three channels to", "三个通道已保存到");
        TEXT.put("Run this command from the parent folder after installing lab_bridge.", "安装 lab_bridge 后，在所选父目录执行下面的命令。");
        TEXT.put("Use unsigned 8-bit or 16-bit grayscale planes only.", "请选择无符号 8 位或 16 位灰度单图。请先拆分堆栈或多通道图像。");
        TEXT.put("Channel dimensions differ. Register them first.", "三张图的尺寸不一致，请先配准。");
        TEXT.put("Choose a different image for each channel.", "每个通道须选择不同的图像。");
        TEXT.put("lab_bridge_input already exists. Choose another folder.", "lab_bridge_input 已存在，请换一个父目录，避免覆盖。");
    }

    /** AWT's logical font may follow a non-Chinese system locale on Windows. */
    public static Font uiFont(Font original) {
        if (Boolean.getBoolean("imagej.english")) return original;
        Font base = original == null ? new Font("Dialog", Font.PLAIN, 13) : original;
        for (String family : new String[] {"Microsoft YaHei UI", "Microsoft YaHei",
                "PingFang SC", "Noto Sans CJK SC", "WenQuanYi Micro Hei", "SimSun"}) {
            Font candidate = new Font(family, base.getStyle(), base.getSize());
            if (!candidate.getFamily().equalsIgnoreCase("Dialog")
                    && candidate.canDisplayUpTo("文件编辑图像处理测量导出") < 0) return candidate;
        }
        return base;
    }

    public static String text(String value) {
        if (value == null || Boolean.getBoolean("imagej.english")) return value;
        String key = value.trim();
        String suffix = "";
        if (key.endsWith("...")) {
            key = key.substring(0, key.length() - 3);
            suffix = "...";
        } else if (key.endsWith(":")) {
            key = key.substring(0, key.length() - 1);
            suffix = ":";
        }
        String result = TEXT.get(key);
        return result == null ? value : result + suffix;
    }

    // Native AWT peers render the translated label. ImageJ, macros and plugins
    // still see the original string, including significant trailing spaces.
    public static class Item extends MenuItem {
        private String original;

        public Item(String label) {
            super(label);
            original = label;
            setActionCommand(label);
        }

        public Item(String label, MenuShortcut shortcut) {
            super(label, shortcut);
            original = label;
            setActionCommand(label);
        }

        @Override public String getLabel() {
            return original == null ? super.getLabel() : original;
        }

        @Override public void setLabel(String label) {
            if (original != null && original.equals(getActionCommand())) setActionCommand(label);
            original = label;
            super.setLabel(text(label));
        }

        @Override public void addNotify() {
            super.addNotify();
            super.setLabel(text(original));
        }
    }

    public static class Menu extends java.awt.Menu {
        private String original;

        public Menu(String label) {
            super(label);
            original = label;
        }

        @Override public String getLabel() {
            return original == null ? super.getLabel() : original;
        }

        @Override public void setLabel(String label) {
            original = label;
            super.setLabel(text(label));
        }

        @Override public void addNotify() {
            super.addNotify();
            super.setLabel(text(original));
        }
    }

    public static class CheckItem extends CheckboxMenuItem {
        private String original;

        public CheckItem(String label) {
            super(label);
            original = label;
        }

        public CheckItem(String label, boolean state) {
            super(label, state);
            original = label;
        }

        @Override public String getLabel() {
            return original == null ? super.getLabel() : original;
        }

        @Override public void setLabel(String label) {
            original = label;
            super.setLabel(text(label));
        }

        @Override public void addNotify() {
            super.addNotify();
            super.setLabel(text(original));
        }
    }

    public static class Check extends Checkbox {
        private String original;

        public Check(String label) {
            super(label);
            original = label;
        }

        public Check(String label, CheckboxGroup group, boolean state) {
            super(label, group, state);
            original = label;
        }

        @Override public String getLabel() {
            return original == null ? super.getLabel() : original;
        }

        @Override public void setLabel(String label) {
            original = label;
            super.setLabel(text(label));
        }

        @Override public void addNotify() {
            super.addNotify();
            super.setLabel(text(original));
        }
    }

    public static class Button extends java.awt.Button {
        private String original;

        public Button(String label) {
            super(label);
            original = label;
            setActionCommand(label);
        }

        @Override public String getLabel() {
            return original == null ? super.getLabel() : original;
        }

        @Override public void setLabel(String label) {
            if (original != null && original.equals(getActionCommand())) setActionCommand(label);
            original = label;
            super.setLabel(text(label));
        }

        @Override public void addNotify() {
            super.addNotify();
            super.setLabel(text(original));
        }
    }
}

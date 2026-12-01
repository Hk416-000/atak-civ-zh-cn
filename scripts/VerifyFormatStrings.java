import java.io.File;
import java.util.Date;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.xml.parsers.DocumentBuilderFactory;
import org.w3c.dom.Document;
import org.w3c.dom.Element;
import org.w3c.dom.NodeList;

/**
 * Verifies every formatted Android string resource against JVM String.format()
 * using Locale.SIMPLIFIED_CHINESE to prevent runtime IllegalFormatException.
 * Supports positional args (%1$s), relative indexing (%<s), and date/time suffixes (%tY).
 */
public class VerifyFormatStrings {
    private static final Pattern FMT = Pattern.compile(
            "%(?:(\\d+)\\$)?(<)?([-#+ 0,(]*)(\\d*)(?:\\.(\\d+))?([tT][A-Za-z]|[bBhHsScCdoxXeEfgGaA%n])");

    private static String androidUnescape(String s) {
        if (s == null) {
            return "";
        }
        if (s.length() >= 2 && s.startsWith("\"") && s.endsWith("\"")) {
            s = s.substring(1, s.length() - 1);
        }
        return s.replace("\\'", "'")
                .replace("\\\"", "\"")
                .replace("\\n", "\n")
                .replace("\\t", "\t");
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 1) {
            System.err.println("Usage: java VerifyFormatStrings <path/to/strings.xml>");
            System.exit(2);
        }
        DocumentBuilderFactory dbf = DocumentBuilderFactory.newInstance();
        Document doc = dbf.newDocumentBuilder().parse(new File(args[0]));
        NodeList nodes = doc.getElementsByTagName("string");
        int tested = 0;
        int failed = 0;
        for (int i = 0; i < nodes.getLength(); i++) {
            Element el = (Element) nodes.item(i);
            String name = el.getAttribute("name");
            String text = androidUnescape(el.getTextContent());
            Matcher m = FMT.matcher(text);
            Map<Integer, Character> argTypes = new TreeMap<>();
            int implicitIdx = 0;
            int lastIdx = 0;
            boolean hasReal = false;
            while (m.find()) {
                String convStr = m.group(6);
                char conv = convStr.charAt(0);
                if (conv == '%' || conv == 'n') {
                    continue;
                }
                hasReal = true;
                int idx;
                if (m.group(1) != null) {
                    idx = Integer.parseInt(m.group(1));
                } else if (m.group(2) != null) {
                    idx = Math.max(1, lastIdx);
                } else {
                    idx = ++implicitIdx;
                }
                lastIdx = idx;
                argTypes.put(idx, Character.toLowerCase(conv));
            }
            if (!hasReal) {
                continue;
            }
            int maxIdx = 0;
            for (int k : argTypes.keySet()) {
                if (k > maxIdx) {
                    maxIdx = k;
                }
            }
            Object[] fmtArgs = new Object[maxIdx];
            for (int idx = 1; idx <= maxIdx; idx++) {
                char c = argTypes.getOrDefault(idx, 's');
                if (c == 'd' || c == 'o' || c == 'x') {
                    fmtArgs[idx - 1] = 42;
                } else if (c == 'f' || c == 'e' || c == 'g' || c == 'a') {
                    fmtArgs[idx - 1] = 12.345;
                } else if (c == 'c') {
                    fmtArgs[idx - 1] = 'T';
                } else if (c == 'b') {
                    fmtArgs[idx - 1] = true;
                } else if (c == 't') {
                    fmtArgs[idx - 1] = new Date(1700000000000L);
                } else {
                    fmtArgs[idx - 1] = "TEST";
                }
            }
            try {
                String.format(Locale.SIMPLIFIED_CHINESE, text, fmtArgs);
                tested++;
            } catch (Exception e) {
                System.err.println("FAIL [" + name + "]: " + e + " | text=" + text);
                failed++;
            }
        }
        System.out.println(
                "Java String.format() verified: " + tested + " formatted strings passed, " + failed + " failed.");
        if (failed > 0) {
            System.exit(1);
        }
    }
}

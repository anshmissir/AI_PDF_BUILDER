import os
import re
from datetime import datetime
from tkinter import (
    Tk, StringVar, filedialog, ttk, Text, END, N, S, E, W, messagebox, BooleanVar
)
from fpdf import FPDF
from PIL import Image
import qrcode

# --------- Helpers ---------
def mm(val):  # convert logical spacing if you want; here we keep points/mm simple
    return val

def safe_str(x):
    return "" if x is None else str(x).strip()

def try_load_image(path):
    if not path:
        return None
    try:
        Image.open(path).close()
        return path
    except Exception:
        return None

def generate_qr(temp_png_path, data, box_size=8, border=2):
    img = qrcode.make(data, box_size=box_size, border=border)
    img.save(temp_png_path)
    return temp_png_path

# --------- Templates ---------
class PDFBase(FPDF):
    def header(self):
        # Overridden optionally by templates if needed
        pass
    def footer(self):
        # page number
        self.set_y(-15)
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")

class CertificatePDF(PDFBase):
    def build(self, title, name, subtitle, body, date_text, logo_path=None, sign_path=None, accent_rgb=(108, 52, 235), qr_path=None):
        self.add_page(orientation="L")
        self.set_auto_page_break(auto=True, margin=15)
        # Borders
        self.set_draw_color(*accent_rgb)
        self.set_line_width(1)
        self.rect(10, 10, self.w - 20, self.h - 20)

        # Logo
        if logo_path:
            self.image(logo_path, x=16, y=14, w=30)

        # Title
        self.set_text_color(*accent_rgb)
        self.set_font("Helvetica", "B", 34)
        self.ln(18)
        self.cell(0, 12, safe_str(title or "CERTIFICATE OF COMPLETION"), 0, 1, "C")

        # Subtitle
        self.set_text_color(80, 80, 80)
        self.set_font("Helvetica", "", 14)
        self.ln(3)
        self.cell(0, 8, safe_str(subtitle or "This is to certify that"), 0, 1, "C")

        # Name
        self.set_text_color(0, 0, 0)
        self.set_font("Helvetica", "B", 28)
        self.ln(4)
        self.cell(0, 10, safe_str(name or "FULL NAME"), 0, 1, "C")

        # Body
        self.set_font("Helvetica", "", 13)
        self.set_text_color(60, 60, 60)
        self.ln(5)
        self.multi_cell(0, 8, safe_str(body or "has successfully completed the program."), 0, "C")

        # Date
        self.ln(5)
        self.set_font("Helvetica", "I", 12)
        self.set_text_color(90, 90, 90)
        self.cell(0, 8, safe_str(date_text or datetime.now().strftime("%d %b %Y")), 0, 1, "C")

        # Signature
        if sign_path:
            y = self.get_y() + 8
            self.image(sign_path, x=self.w/2 - 20, y=y, w=40)
            self.set_y(y + 18)
            self.set_font("Helvetica", "", 11)
            self.cell(0, 6, "Authorized Signature", 0, 1, "C")

        # QR
        if qr_path:
            self.image(qr_path, x=self.w - 40, y=self.h - 40, w=28)

class InvitationPDF(PDFBase):
    def build(self, event_name, host, date_time, venue, message, logo_path=None, accent_rgb=(20, 120, 255), qr_path=None):
        self.add_page()
        self.set_auto_page_break(auto=True, margin=15)

        # Header bar
        self.set_fill_color(*accent_rgb)
        self.rect(0, 0, self.w, 28, "F")
        if logo_path:
            self.image(logo_path, x=10, y=4, w=20)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 20)
        self.set_y(6)
        self.cell(0, 12, safe_str(event_name or "Event Invitation"), 0, 1, "C")

        # Body
        self.set_text_color(0, 0, 0)
        self.ln(10)
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, f"Host: {safe_str(host or '—')}", 0, 1)
        self.set_font("Helvetica", "", 12)
        self.cell(0, 7, f"Date & Time: {safe_str(date_time or '—')}", 0, 1)
        self.cell(0, 7, f"Venue: {safe_str(venue or '—')}", 0, 1)

        self.ln(6)
        self.set_font("Helvetica", "", 12)
        self.multi_cell(0, 7, safe_str(message or "You are cordially invited."))

        if qr_path:
            self.ln(6)
            self.set_font("Helvetica", "I", 10)
            self.cell(0, 6, "Scan the QR for RSVP / details", 0, 1)
            self.image(qr_path, x=self.get_x(), y=self.get_y()+2, w=30)

class ReportPDF(PDFBase):
    def build(self, title, author, sections, logo_path=None, qr_path=None):
        self.add_page()
        self.set_auto_page_break(auto=True, margin=15)
        # Header with logo
        if logo_path:
            self.image(logo_path, x=10, y=10, w=20)
        self.set_xy(10, 12)
        self.set_font("Helvetica", "B", 20)
        self.cell(0, 10, safe_str(title or "Report"), 0, 1, "C")
        self.set_font("Helvetica", "", 11)
        self.set_text_color(90, 90, 90)
        self.cell(0, 8, f"Author: {safe_str(author or 'Unknown')}", 0, 1, "C")
        self.ln(4)
        self.set_text_color(0, 0, 0)

        # Sections: list of (heading, text)
        for (h, t) in sections or []:
            self.set_font("Helvetica", "B", 14)
            self.cell(0, 8, safe_str(h), 0, 1)
            self.set_font("Helvetica", "", 12)
            self.multi_cell(0, 6, safe_str(t))
            self.ln(2)

        if qr_path:
            self.image(qr_path, x=self.w - 40, y=self.h - 40, w=28)

# --------- “Smart Fill” (very simple NLP-ish key extraction) ---------
def smart_fill(prompt):
    """
    Extracts common fields from a free-text prompt.
    Not perfect, but helpful for quick population.
    """
    out = {
        "name": None,
        "course": None,
        "date": None,
        "event": None,
        "host": None,
        "venue": None,
        "title": None,
        "url": None,
    }

    if not prompt:
        return out

    # Name (capitalized words)
    m = re.search(r"(?:for|to)\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+){0,3})", prompt)
    if m: out["name"] = m.group(1)

    # Course
    m = re.search(r"(?:course|program|certificate)\s+(?:in|of)\s+([A-Za-z0-9\s&\-]+)", prompt, re.IGNORECASE)
    if m: out["course"] = m.group(1).strip()

    # Date (very loose)
    m = re.search(r"(?:on|date)\s+([0-3]?\d(?:\s|[/-])[A-Za-z]{3,9}(?:\s|[/-])\d{2,4})", prompt, re.IGNORECASE)
    if m: out["date"] = m.group(1).strip()

    # Event
    m = re.search(r"(?:event|invitation|invite)\s+(?:for|to)\s+([A-Za-z0-9 &\-]+)", prompt, re.IGNORECASE)
    if m: out["event"] = m.group(1).strip()

    # Host
    m = re.search(r"(?:host(?:ed)?\s+by|by)\s+([A-Za-z0-9 &.\-]+)", prompt, re.IGNORECASE)
    if m: out["host"] = m.group(1).strip()

    # Venue
    m = re.search(r"(?:at|venue)\s+([A-Za-z0-9 ,&.\-]+)", prompt, re.IGNORECASE)
    if m: out["venue"] = m.group(1).strip()

    # Title
    m = re.search(r"(?:title)\s*:\s*([^\n]+)", prompt, re.IGNORECASE)
    if m: out["title"] = m.group(1).strip()

    # URL
    m = re.search(r"(https?://\S+)", prompt)
    if m: out["url"] = m.group(1).strip()

    return out

# --------- GUI ---------
class App:
    def __init__(self, root):
        root.title("PDF Builder AI (Tkinter + fpdf2)")
        root.geometry("980x700")

        # State
        self.template = StringVar(value="Certificate")
        self.title = StringVar()
        self.name = StringVar()
        self.subtitle = StringVar(value="This is to certify that")
        self.body = StringVar()
        self.date_text = StringVar(value=datetime.now().strftime("%d %b %Y"))
        self.event_name = StringVar()
        self.host = StringVar()
        self.date_time = StringVar()
        self.venue = StringVar()
        self.author = StringVar()
        self.logo_path = StringVar()
        self.sign_path = StringVar()
        self.qr_url = StringVar()
        self.add_qr = BooleanVar(value=False)

        # Smart fill
        self.smart_text = None

        # Layout
        container = ttk.Frame(root, padding=12)
        container.grid(row=0, column=0, sticky=(N, S, E, W))
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        # Template selector
        row = 0
        ttk.Label(container, text="Template:").grid(row=row, column=0, sticky=W)
        cb = ttk.Combobox(container, textvariable=self.template, values=["Certificate", "Invitation", "Report"], state="readonly", width=16)
        cb.grid(row=row, column=1, sticky=W, pady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self._refresh_form())

        # Logo / Sign
        row += 1
        ttk.Label(container, text="Logo Image (optional):").grid(row=row, column=0, sticky=W)
        ttk.Entry(container, textvariable=self.logo_path, width=50).grid(row=row, column=1, sticky=W)
        ttk.Button(container, text="Browse", command=self.pick_logo).grid(row=row, column=2, padx=6)

        row += 1
        ttk.Label(container, text="Signature Image (optional):").grid(row=row, column=0, sticky=W)
        ttk.Entry(container, textvariable=self.sign_path, width=50).grid(row=row, column=1, sticky=W)
        ttk.Button(container, text="Browse", command=self.pick_sign).grid(row=row, column=2, padx=6)

        # Smart fill
        row += 1
        ttk.Label(container, text="Smart Fill (describe what you want):").grid(row=row, column=0, sticky=W, pady=(12,2))
        self.smart_text = Text(container, height=4, width=72)
        self.smart_text.grid(row=row, column=1, columnspan=2, sticky=W, pady=(12,2))
        ttk.Button(container, text="Auto-Fill Fields", command=self.apply_smart_fill).grid(row=row, column=3, padx=8)

        # Fields frame
        row += 1
        self.fields = ttk.LabelFrame(container, text="Fields", padding=10)
        self.fields.grid(row=row, column=0, columnspan=4, sticky=(N, S, E, W), pady=10)
        container.columnconfigure(1, weight=1)
        self._build_fields()

        # QR
        row += 1
        ttk.Checkbutton(container, text="Add QR", variable=self.add_qr, command=self._toggle_qr).grid(row=row, column=0, sticky=W, pady=6)
        ttk.Entry(container, textvariable=self.qr_url, width=60, state="disabled").grid(row=row, column=1, columnspan=2, sticky=W)
        ttk.Label(container, text="(URL to encode)").grid(row=row, column=3, sticky=W)

        # Action buttons
        row += 1
        ttk.Button(container, text="Generate PDF", command=self.generate_pdf).grid(row=row, column=0, pady=14, sticky=W)
        ttk.Button(container, text="Reset", command=self.reset).grid(row=row, column=1, pady=14, sticky=W)

    def _build_fields(self):
        for w in self.fields.winfo_children():
            w.destroy()

        t = self.template.get()
        r = 0
        if t == "Certificate":
            self._add_entry("Title:", self.title, r); r+=1
            self._add_entry("Recipient Name:", self.name, r); r+=1
            self._add_entry("Subtitle:", self.subtitle, r); r+=1
            self._add_entry("Body (achievement):", self.body, r, width=70); r+=1
            self._add_entry("Date Text:", self.date_text, r); r+=1
        elif t == "Invitation":
            self._add_entry("Event Name:", self.event_name, r); r+=1
            self._add_entry("Host:", self.host, r); r+=1
            self._add_entry("Date & Time:", self.date_time, r); r+=1
            self._add_entry("Venue:", self.venue, r, width=70); r+=1
            self._add_entry("Invite Message:", self.body, r, width=70); r+=1
        else:  # Report
            self._add_entry("Title:", self.title, r); r+=1
            self._add_entry("Author:", self.author, r); r+=1

            # Sections: we'll reuse 'body' var to store a pipe-separated sections input
            tip = ("Enter sections as: Heading :: Paragraph. One per line.\n"
                   "Example:\nBackground :: This project aims to...\nResults :: We observed...")
            ttk.Label(self.fields, text=tip).grid(row=r, column=0, columnspan=3, sticky=W, pady=(4,6))
            r += 1
            self._add_entry("Sections (one per line):", self.body, r, width=80); r+=1

    def _add_entry(self, label, var, row, width=50):
        ttk.Label(self.fields, text=label).grid(row=row, column=0, sticky=W, pady=3)
        ttk.Entry(self.fields, textvariable=var, width=width).grid(row=row, column=1, sticky=W, pady=3)

    def _refresh_form(self):
        self._build_fields()

    def _toggle_qr(self):
        state = "normal" if self.add_qr.get() else "disabled"
        try:
            # qr entry is the only Entry at (row where it is), but we stored its variable already
            self.fields.master.grid_slaves()  # noop just to ensure widget exists
        except:
            pass
        # find the qr entry: it's the Entry with textvariable=self.qr_url created earlier
        # easier approach: configure directly (we kept a reference in the grid call)
        # So we will reconfigure every Entry in container that has the same textvariable—simplified here:
        for child in self.fields.master.winfo_children():
            if isinstance(child, ttk.Entry) and str(child.cget("textvariable")) == str(self.qr_url):
                child.configure(state=state)

    def pick_logo(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
        if p: self.logo_path.set(p)

    def pick_sign(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
        if p: self.sign_path.set(p)

    def apply_smart_fill(self):
        prompt = self.smart_text.get("1.0", END).strip()
        parsed = smart_fill(prompt)

        # Try to map to fields sensibly
        if parsed.get("name"):
            self.name.set(parsed["name"])
        if parsed.get("course"):
            if not self.body.get():
                self.body.set(f"has successfully completed {parsed['course']}.")
            if not self.title.get():
                self.title.set("CERTIFICATE OF COMPLETION")
        if parsed.get("date"):
            self.date_text.set(parsed["date"])
            self.date_time.set(parsed["date"])
        if parsed.get("event"):
            self.event_name.set(parsed["event"])
        if parsed.get("host"):
            self.host.set(parsed["host"])
        if parsed.get("venue"):
            self.venue.set(parsed["venue"])
        if parsed.get("title") and not self.title.get():
            self.title.set(parsed["title"])
        if parsed.get("url"):
            self.qr_url.set(parsed["url"])
            self.add_qr.set(True)
            self._toggle_qr()

        messagebox.showinfo("Smart Fill", "Auto-filled what I could. Please review the fields.")

    def generate_pdf(self):
        # Validate images
        logo = try_load_image(self.logo_path.get())
        sign = try_load_image(self.sign_path.get())

        # Optional QR
        qr_png = None
        if self.add_qr.get() and self.qr_url.get().strip():
            qr_png = os.path.join(os.getcwd(), "_temp_qr.png")
            try:
                generate_qr(qr_png, self.qr_url.get().strip())
            except Exception as e:
                messagebox.showerror("QR Error", f"Could not generate QR: {e}")
                qr_png = None

        t = self.template.get()
        filename = filedialog.asksaveasfilename(
            title="Save PDF As",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"{t}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        )
        if not filename:
            return

        try:
            if t == "Certificate":
                pdf = CertificatePDF(unit="mm", format="A4")
                pdf.build(
                    title=self.title.get(),
                    name=self.name.get(),
                    subtitle=self.subtitle.get(),
                    body=self.body.get(),
                    date_text=self.date_text.get(),
                    logo_path=logo,
                    sign_path=sign,
                    qr_path=qr_png
                )
            elif t == "Invitation":
                pdf = InvitationPDF(unit="mm", format="A4")
                pdf.build(
                    event_name=self.event_name.get(),
                    host=self.host.get(),
                    date_time=self.date_time.get(),
                    venue=self.venue.get(),
                    message=self.body.get(),
                    logo_path=logo,
                    qr_path=qr_png
                )
            else:  # Report
                # Parse sections: lines of "Heading :: Paragraph"
                sections = []
                for line in self.body.get().splitlines():
                    if "::" in line:
                        h, p = line.split("::", 1)
                        sections.append((h.strip(), p.strip()))
                    elif line.strip():
                        sections.append((line.strip(), ""))

                pdf = ReportPDF(unit="mm", format="A4")
                pdf.build(
                    title=self.title.get(),
                    author=self.author.get(),
                    sections=sections,
                    logo_path=logo,
                    qr_path=qr_png
                )

            pdf.output(filename)
            messagebox.showinfo("Success", f"PDF saved:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to build PDF:\n{e}")
        finally:
            if qr_png and os.path.exists(qr_png):
                try: os.remove(qr_png)
                except: pass

    def reset(self):
        self.title.set("")
        self.name.set("")
        self.subtitle.set("This is to certify that")
        self.body.set("")
        self.date_text.set(datetime.now().strftime("%d %b %Y"))
        self.event_name.set("")
        self.host.set("")
        self.date_time.set("")
        self.venue.set("")
        self.author.set("")
        self.logo_path.set("")
        self.sign_path.set("")
        self.qr_url.set("")
        self.add_qr.set(False)
        self.smart_text.delete("1.0", END)
        self._toggle_qr()

def main():
    root = Tk()
    # Native OS theming
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except Exception:
        pass
    App(root)
    root.mainloop()

if __name__ == "__main__":
    main()

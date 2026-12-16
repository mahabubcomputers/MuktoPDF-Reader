package com.muktopdf.reader
import android.net.Uri; import android.os.Bundle; import android.widget.*; import androidx.appcompat.app.AppCompatActivity
import com.github.barteksc.pdfviewer.PDFView; import com.github.barteksc.pdfviewer.scroll.DefaultScrollHandle
class PdfViewerActivity : AppCompatActivity() {
    private lateinit var pdfView: PDFView; private lateinit var btnNight: Button
    private var night = false; private var page = 0; private var uri: Uri? = null
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState); setContentView(R.layout.activity_pdf_viewer)
        pdfView = findViewById(R.id.pdfView); btnNight = findViewById(R.id.btnNightMode)
        findViewById<TextView>(R.id.tvTitle).text = intent.getStringExtra("FILE_NAME") ?: "MuktoPDF"
        uri = intent.getStringExtra("FILE_URI")?.let { Uri.parse(it) }
        if (uri == null) { finish(); return }
        loadPdf()
        btnNight.setOnClickListener { night = !night; btnNight.text = if (night) "ডে মোড" else "নাইট মোড"; loadPdf() }
    }
    private fun loadPdf() {
        uri?.let { pdfView.fromUri(it).defaultPage(page).enableSwipe(true).enableDoubletap(true)
            .nightMode(night).scrollHandle(DefaultScrollHandle(this)).onPageChange { p, _ -> page = p }.spacing(8).load() }
    }
}

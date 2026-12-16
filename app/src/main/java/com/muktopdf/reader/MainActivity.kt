package com.muktopdf.reader
import android.Manifest; import android.content.*; import android.content.pm.PackageManager; import android.net.Uri
import android.os.*; import android.provider.*; import android.text.*; import android.view.View; import android.widget.*
import androidx.activity.result.contract.ActivityResultContracts; import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat; import androidx.core.content.ContextCompat; import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.*; import com.google.android.material.floatingactionbutton.ExtendedFloatingActionButton
import kotlinx.coroutines.*; import java.util.Locale
class MainActivity : AppCompatActivity() {
    private lateinit var rv: RecyclerView; private lateinit var pb: ProgressBar
    private lateinit var tvEmpty: TextView; private lateinit var etSearch: EditText
    private lateinit var adapter: PdfAdapter; private var allPdfs = listOf<PdfFile>()
    private val picker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { u ->
        u?.let { openPdf(it, getName(it)) }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState); setContentView(R.layout.activity_main)
        rv = findViewById(R.id.recyclerView); pb = findViewById(R.id.progressBar)
        tvEmpty = findViewById(R.id.tvEmpty); etSearch = findViewById(R.id.etSearch)
        rv.layoutManager = LinearLayoutManager(this)
        adapter = PdfAdapter(emptyList()) { openPdf(it.uri, it.name) }; rv.adapter = adapter
        findViewById<ExtendedFloatingActionButton>(R.id.fabOpenFile).setOnClickListener { picker.launch(arrayOf("application/pdf")) }
        etSearch.addTextChangedListener(object : TextWatcher {
            override fun afterTextChanged(s: Editable?) {
                val q = s.toString().trim().lowercase(Locale.ROOT)
                val f = if (q.isEmpty()) allPdfs else allPdfs.filter { it.name.lowercase(Locale.ROOT).contains(q) }
                adapter.updateList(f); tvEmpty.visibility = if (f.isEmpty()) View.VISIBLE else View.GONE
            }
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
        })
        if (Build.VERSION.SDK_INT <= 32 && ContextCompat.checkSelfPermission(this, Manifest.permission.READ_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED)
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.READ_EXTERNAL_STORAGE), 101)
        else loadPdfs()
    }
    override fun onRequestPermissionsResult(r: Int, p: Array<out String>, g: IntArray) { super.onRequestPermissionsResult(r, p, g); loadPdfs() }
    private fun openPdf(u: Uri, n: String) = startActivity(Intent(this, PdfViewerActivity::class.java).putExtra("FILE_URI", u.toString()).putExtra("FILE_NAME", n))
    private fun loadPdfs() {
        pb.visibility = View.VISIBLE
        lifecycleScope.launch(Dispatchers.IO) {
            val list = mutableListOf<PdfFile>()
            val col = if (Build.VERSION.SDK_INT >= 29) MediaStore.Files.getContentUri(MediaStore.VOLUME_EXTERNAL) else MediaStore.Files.getContentUri("external")
            contentResolver.query(col, arrayOf(MediaStore.Files.FileColumns._ID, MediaStore.Files.FileColumns.DISPLAY_NAME, MediaStore.Files.FileColumns.SIZE),
                "${MediaStore.Files.FileColumns.MIME_TYPE} = ?", arrayOf("application/pdf"), "${MediaStore.Files.FileColumns.DATE_MODIFIED} DESC")?.use { c ->
                val idC = c.getColumnIndexOrThrow(MediaStore.Files.FileColumns._ID)
                val nmC = c.getColumnIndexOrThrow(MediaStore.Files.FileColumns.DISPLAY_NAME)
                val szC = c.getColumnIndexOrThrow(MediaStore.Files.FileColumns.SIZE)
                while (c.moveToNext()) {
                    val kb = c.getLong(szC) / 1024.0; val mb = kb / 1024.0
                    val sz = if (mb >= 1) String.format(Locale.US, "%.2f MB", mb) else String.format(Locale.US, "%.0f KB", kb)
                    list.add(PdfFile(ContentUris.withAppendedId(col, c.getLong(idC)), c.getString(nmC) ?: "Doc.pdf", sz))
                }
            }
            withContext(Dispatchers.Main) {
                pb.visibility = View.GONE; allPdfs = list; adapter.updateList(list)
                tvEmpty.visibility = if (list.isEmpty()) View.VISIBLE else View.GONE
            }
        }
    }
    private fun getName(u: Uri): String {
        var n = "Document.pdf"
        contentResolver.query(u, null, null, null, null)?.use { if (it.moveToFirst()) { val i = it.getColumnIndex(OpenableColumns.DISPLAY_NAME); if (i != -1) n = it.getString(i) } }
        return n
    }
}

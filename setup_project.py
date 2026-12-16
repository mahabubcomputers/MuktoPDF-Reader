import os

def create_file(path, content):
    if os.path.dirname(path): os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created: {path}")

create_file(".github/workflows/build.yml", """name: Build MuktoPDF Release & Debug
on:
  push:
    branches: [ "main", "master" ]
  workflow_dispatch:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'
      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v3
        with:
          gradle-version: '8.2'
      - name: Build Debug APK
        run: gradle assembleDebug
      - name: Build Release App Bundle
        run: gradle bundleRelease
      - name: Upload Debug APK
        uses: actions/upload-artifact@v4
        with:
          name: MuktoPDF-Test-APK
          path: app/build/outputs/apk/debug/app-debug.apk
      - name: Upload Play Store AAB
        uses: actions/upload-artifact@v4
        with:
          name: MuktoPDF-PlayStore-AAB
          path: app/build/outputs/bundle/release/app-release.aab
""")

create_file("settings.gradle", """pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral(); maven { url 'https://jitpack.io' } }
}
rootProject.name = "MuktoPDF"
include ':app'
""")

create_file("build.gradle", """plugins {
    id 'com.android.application' version '8.2.0' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.20' apply false
}
""")

create_file("gradle.properties", """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
""")

create_file("app/proguard-rules.pro", """-keep class com.shockwave.** { *; }
""")
create_file("app/build.gradle", """plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}
android {
    namespace 'com.muktopdf.reader'
    compileSdk 34
    defaultConfig {
        applicationId "com.muktopdf.reader"
        minSdk 21
        targetSdk 34
        versionCode 1
        versionName "1.0.0"
    }
    buildTypes {
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = '17' }
}
dependencies {
    implementation 'androidx.core:core-ktx:1.12.0'
    implementation 'androidx.appcompat:appcompat:1.6.1'
    implementation 'com.google.android.material:material:1.11.0'
    implementation 'androidx.constraintlayout:constraintlayout:2.1.4'
    implementation 'org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3'
    implementation 'com.github.mhiew:android-pdf-viewer:3.2.0-beta.3'
}
""")

create_file("app/src/main/AndroidManifest.xml", """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://android.com">
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />
    <application
        android:allowBackup="true"
        android:label="MuktoPDF"
        android:theme="@style/Theme.MaterialComponents.DayNight.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <activity android:name=".PdfViewerActivity" android:exported="false" />
    </application>
</manifest>
""")

create_file("app/src/main/res/layout/item_pdf.xml", """<?xml version="1.0" encoding="utf-8"?>
<androidx.cardview.widget.CardView xmlns:android="http://android.com"
    xmlns:app="http://android.com"
    android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_margin="6dp" app:cardCornerRadius="8dp" app:cardElevation="2dp">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
        android:gravity="center_vertical" android:orientation="horizontal" android:padding="12dp">
        <TextView android:layout_width="44dp" android:layout_height="44dp"
            android:background="#D32F2F" android:gravity="center" android:text="PDF"
            android:textColor="#FFFFFF" android:textStyle="bold" />
        <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_marginStart="12dp" android:layout_weight="1" android:orientation="vertical">
            <TextView android:id="@+id/tvPdfName" android:layout_width="match_parent"
                android:layout_height="wrap_content" android:ellipsize="end" android:maxLines="2"
                android:textColor="#212121" android:textSize="16sp" android:textStyle="bold" />
            <TextView android:id="@+id/tvPdfSize" android:layout_width="wrap_content"
                android:layout_height="wrap_content" android:layout_marginTop="4dp"
                android:textColor="#757575" android:textSize="13sp" />
        </LinearLayout>
    </LinearLayout>
</androidx.cardview.widget.CardView>
""")
create_file("app/src/main/res/layout/activity_main.xml", """<?xml version="1.0" encoding="utf-8"?>
<RelativeLayout xmlns:android="http://android.com"
    android:layout_width="match_parent" android:layout_height="match_parent" android:background="#F5F5F5">
    <LinearLayout android:id="@+id/headerLayout" android:layout_width="match_parent"
        android:layout_height="wrap_content" android:background="#1565C0"
        android:orientation="vertical" android:padding="16dp">
        <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
            android:text="MuktoPDF" android:textColor="#FFFFFF" android:textSize="22sp" android:textStyle="bold" />
        <EditText android:id="@+id/etSearch" android:layout_width="match_parent" android:layout_height="45dp"
            android:layout_marginTop="12dp" android:background="@android:drawable/edit_text"
            android:hint="PDF খুঁজুন..." android:paddingHorizontal="12dp" android:singleLine="true" />
    </LinearLayout>
    <ProgressBar android:id="@+id/progressBar" android:layout_width="wrap_content"
        android:layout_height="wrap_content" android:layout_centerInParent="true" android:visibility="gone" />
    <TextView android:id="@+id/tvEmpty" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:layout_centerInParent="true" android:text="কোনো PDF পাওয়া যায়নি" android:visibility="gone" />
    <androidx.recyclerview.widget.RecyclerView android:id="@+id/recyclerView"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:layout_below="@id/headerLayout" android:padding="8dp" />
    <com.google.android.material.floatingactionbutton.ExtendedFloatingActionButton
        android:id="@+id/fabOpenFile" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:layout_alignParentEnd="true" android:layout_alignParentBottom="true"
        android:layout_margin="16dp" android:backgroundTint="#1565C0" android:text="ফাইল বাছুন" android:textColor="#FFFFFF" />
</RelativeLayout>
""")

create_file("app/src/main/res/layout/activity_pdf_viewer.xml", """<?xml version="1.0" encoding="utf-8"?>
<RelativeLayout xmlns:android="http://android.com"
    android:layout_width="match_parent" android:layout_height="match_parent">
    <LinearLayout android:id="@+id/topBar" android:layout_width="match_parent" android:layout_height="56dp"
        android:background="#1565C0" android:gravity="center_vertical" android:paddingHorizontal="12dp">
        <TextView android:id="@+id/tvTitle" android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:ellipsize="end" android:maxLines="1"
            android:textColor="#FFFFFF" android:textSize="17sp" android:textStyle="bold" />
        <Button android:id="@+id/btnNightMode" android:layout_width="wrap_content" android:layout_height="40dp"
            android:backgroundTint="#0D47A1" android:text="নাইট মোড" android:textColor="#FFFFFF" />
    </LinearLayout>
    <com.github.barteksc.pdfviewer.PDFView android:id="@+id/pdfView"
        android:layout_width="match_parent" android:layout_height="match_parent" android:layout_below="@id/topBar" />
</RelativeLayout>
""")

create_file("app/src/main/java/com/muktopdf/reader/PdfFile.kt", """package com.muktopdf.reader
import android.net.Uri
data class PdfFile(val uri: Uri, val name: String, val sizeText: String)
""")

create_file("app/src/main/java/com/muktopdf/reader/PdfAdapter.kt", """package com.muktopdf.reader
import android.view.*; import android.widget.TextView; import androidx.recyclerview.widget.RecyclerView
class PdfAdapter(private var list: List<PdfFile>, private val click: (PdfFile) -> Unit) :
    RecyclerView.Adapter<PdfAdapter.VH>() {
    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val name: TextView = v.findViewById(R.id.tvPdfName)
        val size: TextView = v.findViewById(R.id.tvPdfSize)
    }
    override fun onCreateViewHolder(p: ViewGroup, t: Int) =
        VH(LayoutInflater.from(p.context).inflate(R.layout.item_pdf, p, false))
    override fun onBindViewHolder(h: VH, pos: Int) {
        val item = list[pos]; h.name.text = item.name; h.size.text = item.sizeText
        h.itemView.setOnClickListener { click(item) }
    }
    override fun getItemCount() = list.size
    fun updateList(newList: List<PdfFile>) { list = newList; notifyDataSetChanged() }
}
""")
create_file("app/src/main/java/com/muktopdf/reader/PdfViewerActivity.kt", """package com.muktopdf.reader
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
""")

create_file("app/src/main/java/com/muktopdf/reader/MainActivity.kt", """package com.muktopdf.reader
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
""")
print("\nসব ফাইল সফলভাবে তৈরি হয়েছে!")

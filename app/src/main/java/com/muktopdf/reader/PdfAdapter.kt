package com.muktopdf.reader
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

// GlassOS RU: archive folder by Khvtn, 2026-12-06. Original GlassOS: Abhishek Kaisar; GPL-3.0.
package io.github.abhishekkaisar.glassos

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF

/** A launcher folder, not an installed package. Archived packages stay installed and launch normally. */
object Archive {
    const val PKG = "glassos:archive"
    const val EXTRA_OPEN = BuildConfig.APPLICATION_ID + ".OPEN_ARCHIVE"

    private val icon: Bitmap by lazy {
        Bitmap.createBitmap(192, 192, Bitmap.Config.ARGB_8888).also { bitmap ->
            val canvas = Canvas(bitmap)
            val paint = Paint(Paint.ANTI_ALIAS_FLAG)
            paint.color = 0xFFA8C9FF.toInt()
            canvas.drawRoundRect(RectF(20f, 43f, 94f, 85f), 12f, 12f, paint)
            paint.color = 0xFF79AAFF.toInt()
            canvas.drawRoundRect(RectF(20f, 59f, 172f, 150f), 14f, 14f, paint)
            paint.color = 0xFFE7F0FF.toInt()
            canvas.drawRoundRect(RectF(64f, 91f, 128f, 101f), 5f, 5f, paint)
            paint.color = Color.WHITE
            paint.alpha = 40
            canvas.drawRoundRect(RectF(21f, 60f, 171f, 72f), 8f, 8f, paint)
        }
    }

    fun entry() = AppEntry(PKG, "Архив", icon, false, 0xFF203D72.toInt())
}

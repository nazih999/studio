package com.example.screenshots.markup

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.util.AttributeSet
import android.view.MotionEvent
import android.view.View

class DrawView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null, defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    private val paint = Paint().apply {
        color = 0xFFFF0000.toInt() // Red color
        isAntiAlias = true
        strokeWidth = 10f
        style = Paint.Style.STROKE
    }

    private val points = mutableListOf<Pair<Float, Float>>()

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        for (i in 0 until points.size - 1) {
            canvas.drawLine(points[i].first, points[i].second, points[i + 1].first, points[i + 1].second, paint)
        }
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        when (event.action) {
            MotionEvent.ACTION_DOWN -> points.add(Pair(event.x, event.y))
            MotionEvent.ACTION_MOVE -> {
                points.add(Pair(event.x, event.y))
                invalidate()
            }
        }
        return true
    }
}

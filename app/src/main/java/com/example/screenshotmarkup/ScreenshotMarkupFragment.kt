package com.example.screenshotmarkup

import android.os.Bundle
import androidx.fragment.app.Fragment
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import com.example.screenshotmarkup.databinding.ScreenshotMarkupFragmentBinding

class ScreenshotMarkupFragment : Fragment() {

    private lateinit var binding: ScreenshotMarkupFragmentBinding

    override fun onCreateView(
        inflater: LayoutInflater, container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View {
        // Inflate the layout for this fragment
        binding = DataBindingUtil.inflate(inflater, R.layout.screenshot_markup_fragment, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        // Set up drawing tools and sharing capabilities
        binding.arrowButton.setOnClickListener {
            // Handle arrow button click
        }
        binding.circleButton.setOnClickListener {
            // Handle circle button click
        }
        binding.rectangleButton.setOnClickListener {
            // Handle rectangle button click
        }
        binding.shareButton.setOnClickListener {
            // Handle share button click
        }
    }
}

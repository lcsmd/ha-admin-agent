# Voice Features for HA Admin Agent
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Features Added

### 1. Text-to-Speech (TTS) Toggle
- **Location**: Top-right header, next to Refresh and Reset buttons
- **Button**: <i class="fas fa-volume-up"></i> TTS Off/On
- **Functionality**: 
  - Click to toggle TTS on/off
  - When enabled, the assistant will speak all responses aloud
  - Uses browser's built-in Web Speech API (SpeechSynthesis)
  - Automatically cleans markdown formatting for better speech
  - Prefers Google or Microsoft voices for best quality

### 2. Voice Input (Speech-to-Text)
- **Location**: Left side of message input field
- **Button**: Green microphone button <i class="fas fa-microphone"></i>
- **Functionality**:
  - Click the microphone button to start voice recording
  - Button turns red and pulses while listening
  - Speak your command naturally
  - Automatically converts speech to text and sends the message
  - Uses browser's built-in Web Speech Recognition API
  - Status messages show below the input field

## Browser Compatibility

### Text-to-Speech (TTS)
- ✅ Chrome/Edge (Excellent - high quality voices)
- ✅ Safari (Good)
- ✅ Firefox (Basic support)

### Voice Input (STT)
- ✅ Chrome/Edge (Excellent)
- ✅ Safari (Good)  
- ❌ Firefox (Not supported - will show error message)

## How to Use

### Enable Voice Output:
1. Click the "TTS Off" button in the top-right
2. It will change to "TTS On" with green background
3. You'll hear a test message: "Text to speech enabled"
4. All future assistant responses will be spoken aloud
5. Click again to disable

### Use Voice Input:
1. Click the green microphone button (left of text input)
2. Button turns red and you'll see "Listening... Speak now"
3. Speak your question clearly (e.g., "What lights are in the living room?")
4. The system will transcribe and automatically send your message
5. You'll see "Heard: [your question]" briefly

### Combined Usage:
- Enable TTS first
- Click microphone and ask a question
- The system will:
  1. Transcribe your speech
  2. Send the question
  3. Get the response
  4. Speak the response back to you
- This creates a fully hands-free voice conversation!

## Technical Details

- Both features use browser native APIs (no external services needed)
- Privacy-friendly: Speech processing happens in the browser
- No additional backend requirements
- Works offline once page is loaded (for TTS)
- STT requires internet connection for speech recognition service

## Troubleshooting

**Voice input not working?**
- Check browser compatibility (use Chrome/Edge/Safari)
- Grant microphone permissions when prompted
- Make sure microphone is working in your system

**TTS not working?**
- Check browser volume
- Make sure text-to-speech voices are installed on your system
- Try toggling TTS off and on again

**Speech sounds robotic?**
- This is normal for built-in voices
- Better quality voices may be available based on your OS
- Chrome typically has the best quality voices

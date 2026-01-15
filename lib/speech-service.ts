/**
 * Speech Service for TTS support in English and Hindi
 */

export class SpeechService {
  private synth: SpeechSynthesis | null = null;
  private voices: SpeechSynthesisVoice[] = [];

  constructor() {
    if (typeof window !== 'undefined') {
      this.synth = window.speechSynthesis;
      this.loadVoices();
    }
  }

  private loadVoices() {
    if (!this.synth) return;
    this.voices = this.synth.getVoices();
    if (this.voices.length === 0) {
      this.synth.onvoiceschanged = () => {
        this.voices = this.synth!.getVoices();
      };
    }
  }

  speak(text: string, lang: 'en' | 'hi') {
    if (!this.synth) return;

    // Stop any current speech
    this.synth.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    
    // Select appropriate voice
    const voice = this.voices.find(v => {
      if (lang === 'hi') {
        return v.lang.startsWith('hi') || v.lang.includes('Hindi');
      } else {
        return v.lang.startsWith('en');
      }
    });

    if (voice) {
      utterance.voice = voice;
    }
    utterance.lang = lang === 'hi' ? 'hi-IN' : 'en-US';
    utterance.rate = 0.9; // Slightly slower for clarity

    this.synth.speak(utterance);
  }
}

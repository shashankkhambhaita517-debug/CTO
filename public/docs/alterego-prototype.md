# AlterEgo-style Silent Speech Prototype (Multilingual: Hindi & English)

## Overview
AlterEgo is a non-invasive, wearable silent speech interface that allows humans to converse in natural language with machines, AI assistants, and other people without uttering any sound, by using peripheral neural signals from internal speech surfaces.

## Key Technical Components

### 1. Peripheral Neural Signals (sEMG)
Unlike brain-computer interfaces (BCI), AlterEgo picks up signals from the peripheral nervous system, specifically the neuromuscular signals in the internal speech apparatus (vocal folds, tongue, jaw). These signals are present even when you "think" words without moving your mouth (subvocalization).

### 2. Hardware Prototype Requirements
To build the physical prototype:

*   **Sensors**: 7-channel bipolar sEMG. 
    *   *AlterEgo specifically used 7 locations* on the face and neck.
*   **Afe (Analog Front End)**: ADS1299 is the gold standard for high-fidelity EMG/EEG.
*   **Feedback**: Bone conduction transducer (e.g., positioned on the mastoid bone) allows the device to speak to you without others hearing and without blocking your ears.

### 3. Sensor Locations (Kapur et al. Configuration)
1.  **Digastric (Anterior belly)**: Under the chin.
2.  **Mylohyoid**: Under the chin.
3.  **Mentalis**: Chin.
4.  **Platysma**: Neck.
5.  **Risorius**: Side of the mouth.
6.  **Zygomaticus major**: Cheek.
7.  **Masseter**: Jaw.

## 3D Model & Mechanical Design
The device should be a wearable headset that ensures consistent electrode contact.

*   **Design Concept**: A C-shaped frame that goes over the ear and curves down to the chin.
*   **Electrode Contact**: Use spring-loaded pins or flexible TPU mounts to ensure the electrodes stay pressed against the skin during jaw movement.
*   **Materials**: 
    *   **Skin-safe Silicone**: For the inner padding.
    *   **TPU (Flexible)**: For the structural harness.
    *   **Silver-coated Nylon/Gold-plated electrodes**: For dry sensing.

## Software Logic (Multilingual)

### Data Collection
For Hindi and English support, you need two distinct datasets:
1.  **English Dataset**: 20-50 common commands or phrases (e.g., "What time is it?", "Call Mom").
2.  **Hindi Dataset**: Equivalent commands in Hindi (e.g., "अभी क्या समय हुआ है?", "माँ को फोन करो").

### Signal Processing Pipeline
1.  **Pre-processing**: 
    *   Band-pass filter: 20–450 Hz.
    *   Notch filter: 50 Hz (India) / 60 Hz (USA).
2.  **Segmentation**: Detecting the start and end of a subvocalization "thought".
3.  **Featurization**: Wavelet transforms or spectrograms of the EMG channels.
4.  **Classification**: 
    *   Current state-of-the-art uses **CNN-LSTM** or **Transformers** to map signal sequences to text.

## How to use this Prototype Code
1.  The `lib/semg/processor.ts` handles the signal windowing and simulated classification.
2.  The `components/SilentSpeech.tsx` provides the UI for testing.
3.  Switch between **English** and **Hindi** using the toggle to load different language models (simulated).

## Next Steps for Production
1.  **Data Acquisition**: Use the hardware to record 500+ samples of each word for each language.
2.  **Training**: Train a TensorFlow.js model and replace the simulation in `predict()`.
3.  **Miniaturization**: Move from ESP32 dev board to a custom PCB with an integrated ADS1299 and Bluetooth LE.

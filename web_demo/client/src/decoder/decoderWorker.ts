export const createDecoderWorker = (sampleRate: number) => {
  const worker = new Worker(
    new URL("/assets/decoderWorker.min.js", import.meta.url),
  );
  worker.postMessage({
    command: "init",
    bufferLength: 960 * sampleRate / 24000, // 40 ms at the output sample rate
    decoderSampleRate: 24000,
    outputBufferSampleRate: sampleRate,
    resampleQuality: 0,
  });
  return worker;
};

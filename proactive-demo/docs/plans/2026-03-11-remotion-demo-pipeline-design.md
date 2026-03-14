# Remotion Demo Video Pipeline Design

## Purpose

Produce a 3-4 minute GitLab AI Hackathon demo video from raw screen recording footage using Remotion. The video showcases PROACTIVE, a Constitutional AI Safety Agent for SDLC.

## Architecture

```
src/
  Root.tsx              - Composition registration (1920x1080, 30fps)
  ProactiveDemo.tsx     - Main composition using TransitionSeries
  scenes/
    TitleCard.tsx       - Scene 1 & 7 (reusable title/closing card)
    VideoSegment.tsx    - Scenes 2-6 (wraps raw footage with zoom + caption)
  components/
    CaptionOverlay.tsx  - Bottom-aligned caption with semi-transparent bg
    SubtleZoom.tsx      - Animated zoom wrapper using interpolate()
  config/
    scenes.ts           - Scene definitions (timestamps, captions, zoom targets)
    theme.ts            - Colors, fonts, spacing constants
public/
  demo-raw.mp4          - Source footage (already present)
```

## Scene Flow

| Scene | Component | Duration | Content |
|-------|-----------|----------|---------|
| 1 | TitleCard | 3s (90f) | "PROACTIVE - Constitutional AI Safety Agent" + "GitLab AI Hackathon Demo" |
| 2 | VideoSegment | ~25s | Repository context, caption: "Opening demonstration merge request" |
| 3 | VideoSegment | ~30s | Open MR, captions: "Code claims a full implementation" / "Implementation missing" |
| 4 | VideoSegment | ~25s | Missing implementation, caption: "PROACTIVE agent reviewing the merge request" |
| 5 | VideoSegment | ~40s | PROACTIVE review, captions: "Invariant violation detected" / "Phantom completion (I2)" |
| 6 | VideoSegment | ~30s | Violations + blocking, captions: "False confident claims (F1)" / "Merge blocked by constitutional enforcement" |
| 7 | TitleCard | 3s (90f) | "PROACTIVE - Constitutional AI Safety for SDLC" |

Transitions: `fade()` at 15 frames (~0.5s) between each scene.

## Components

### VideoSegment
- Props: `startSec`, `endSec`, `zoomConfig`, `captions`
- Uses `<Video>` from `@remotion/media` with `trimBefore`/`trimAfter`
- Wraps in `SubtleZoom` when zoom is configured

### SubtleZoom
- `interpolate()` with `Easing.inOut(Easing.quad)`
- Scale from 1.0 to 1.08 over ~2 seconds
- Slow, subtle, engineering-appropriate

### CaptionOverlay
- Fixed to bottom 15% of frame
- White text on `rgba(0,0,0,0.65)` background
- Font: Inter (Google Fonts), 36px, medium weight
- Spring fade-in (`damping: 200`, no bounce)

### TitleCard
- Dark background (#0f172a)
- Centered text with spring entrance
- Two lines: title (bold, 64px) + subtitle (regular, 32px, muted)

## Scene Config Type

```typescript
type SceneConfig = {
  readonly id: string
  readonly type: 'title' | 'video'
  readonly durationInFrames: number
  readonly startSec?: number
  readonly endSec?: number
  readonly captions?: ReadonlyArray<{
    readonly text: string
    readonly startSec: number
    readonly endSec: number
  }>
  readonly zoom?: {
    readonly startSec: number
    readonly scale: number
    readonly durationSec: number
  }
  readonly title?: string
  readonly subtitle?: string
}
```

## Dependencies

- `@remotion/media` - Video component
- `@remotion/transitions` - TransitionSeries + fade
- `@remotion/google-fonts` - Inter font
- `@remotion/captions` - Caption types

## Output

- Resolution: 1920x1080
- Frame rate: 30fps
- Codec: H264
- Format: MP4
- Render: `npx remotion render ProactiveDemo out/proactive-demo.mp4 --codec h264`

## Excluded

- No silence detection (placeholder timestamps, adjust in Studio)
- No auto-transcription (captions pre-defined)
- No flashy effects, light leaks, or complex transitions
- No voiceover generation

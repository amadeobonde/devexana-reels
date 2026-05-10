"""Transition functions for Devexana Reel Generator (moviepy 2.x).

All transitions use ease-out-cubic for natural deceleration.
"""

import moviepy.video.fx as vfx
from moviepy import ImageClip


def ease_out_cubic(t: float) -> float:
    """Ease-out cubic timing function for natural deceleration."""
    return 1 - (1 - t) ** 3


def fade_in(clip: ImageClip, duration: float = 0.5) -> ImageClip:
    """Element fades from 0% to 100% opacity."""
    return clip.with_effects([vfx.CrossFadeIn(duration)])


def fade_out(clip: ImageClip, duration: float = 0.5) -> ImageClip:
    """Element fades from 100% to 0% opacity."""
    return clip.with_effects([vfx.CrossFadeOut(duration)])


def slide_up(clip: ImageClip, final_pos: tuple, duration: float = 0.5, offset: int = 100) -> ImageClip:
    """Element slides up from below final position while fading in."""
    fx, fy = final_pos
    clip_start = clip.start

    def position_func(t):
        elapsed = t - clip_start
        if elapsed < 0:
            progress = 0.0
        else:
            progress = min(elapsed / duration, 1.0)
        eased = ease_out_cubic(progress)
        current_offset = offset * (1 - eased)
        return (fx, fy + current_offset)

    return clip.with_position(position_func).with_effects([vfx.CrossFadeIn(duration)])


def ken_burns_zoom(clip: ImageClip, start_scale: float = 1.0, end_scale: float = 1.05) -> ImageClip:
    """Subtle Ken Burns zoom effect on a clip while it's visible."""
    clip_dur = clip.duration if clip.duration else 1.0

    def resize_func(t):
        progress = min(max(t / clip_dur, 0), 1)
        return start_scale + (end_scale - start_scale) * progress

    return clip.with_effects([vfx.Resize(resize_func)])

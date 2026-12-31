"""How layers move: each motion is a CSS class, and its keyframes are here."""

from enum import StrEnum

from .pixels import SCALE, H


class Motion(StrEnum):
    """The animations. Each value is the name of a CSS class."""

    FIRST = "a"  # Shown in the first half of the cycle.
    SECOND = "b"  # Shown in the second half.
    TWINKLE = "tw"
    RUN = "run"
    RISE = "zzz"
    CLOUD = "cloud"
    KEEPUP = "keepup"
    RAIN = "rain"
    SNOW = "snow"
    LEAF = "leaf"
    BOOM = "boom"
    PAGE = "page"
    FLASH = "flash"
    LOG = "log"  # Its keyframes depend on the commits, so `upstairs.scroll` writes them.


CSS = "".join(
    (
        "@keyframes a{0%,49.99%{opacity:1}50%,100%{opacity:0}}",
        "@keyframes b{0%,49.99%{opacity:0}50%,100%{opacity:1}}",
        "@keyframes tw{0%,100%{opacity:1}50%{opacity:.35}}",
        "@keyframes run{to{transform:translateX(var(--d))}}",
        "@keyframes zzz{0%{opacity:0;transform:translateY(8px)}30%,60%{opacity:1}",
        "100%{opacity:0;transform:translateY(-24px)}}",
        "@keyframes cloud{0%,100%{transform:translateX(0)}50%{transform:translateX(24px)}}",
        "@keyframes keepup{from{transform:translateY(0)}to{transform:translateY(-88px)}}",
        f"@keyframes rain{{to{{transform:translateY({H * SCALE}px)}}}}",
        "@keyframes leaf{0%{opacity:1;transform:translate(0,0)}80%{opacity:1}",
        "100%{opacity:0;transform:translate(-20px,60px)}}",
        "@keyframes boom{0%{opacity:0;transform:scale(.2)}20%{opacity:1}",
        "60%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(1.1)}}",
        "@keyframes page{0%,92%{opacity:0}94%,98%{opacity:1}100%{opacity:0}}",
        "@keyframes flash{0%,90%,93%,100%{opacity:0}91%{opacity:1}94%{opacity:.7}}",
        ".a{animation:a 1s infinite}.b{opacity:0;animation:b 1s infinite}",
        ".tw{animation:tw 4s steps(4) infinite}.run{animation:run 3s infinite}",
        ".zzz{animation:zzz 4.8s steps(12) infinite}.cloud{animation:cloud 60s steps(6) infinite}",
        ".keepup{animation:keepup .55s cubic-bezier(.2,.6,.4,1) infinite alternate}",
        ".rain{animation:rain .8s linear infinite}.snow{animation:rain 9s linear infinite}",
        ".leaf{animation:leaf 5.2s steps(15) infinite}",
        ".boom{opacity:0;animation:boom 3.3s infinite}",
        ".page{opacity:0;animation:page 9s infinite}",
        ".flash{opacity:0;animation:flash 11s infinite}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}",
    )
)

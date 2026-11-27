// CHARM's mark: 3 full heart-shaped petals (top, left, right) meeting at the center,
// with the bottom featuring a half-petal loop that flows continuously into a curved stem.
// Icon sits in a perfect 1:1 box, wordmark and subtitle stacked underneath,
// centered — glow pulsates behind the crisp line art.
export function Logo({ size = 96, showWordmark = true }: { size?: number; showWordmark?: boolean }) {
  // One full heart-petal: apex at the origin (0,0), lobes extending "up".
  // Rotated by 0, 90, and 270 degrees for the top, right, and left petals.
  const petal =
    "M0,0 C0,0 -26,-18 -26,-36 C-26,-48 -18,-55 -10,-55 C-4,-55 0,-51 0,-47 " +
    "C0,-51 4,-55 10,-55 C18,-55 26,-48 26,-36 C26,-18 0,0 0,0 Z";

  // The bottom section: forms the right lobe of a petal, dips into the center cusp at (0,47),
  // and then flows smoothly down and to the left to create the stem.
  const bottomLobeAndStem =
    "M0,0 C0,0 26,18 26,36 C26,48 18,55 10,55 C4,55 0,51 0,47 C0,65 -8,78 -22,88";

  return (
    <div className="flex flex-col items-center">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        {/* Soft ambient bloom behind the whole mark */}
        <span className="charm-clover-ambient-glow absolute inset-[-25%] rounded-full" aria-hidden="true" />

        <svg width={size} height={size} viewBox="-76 -65 152 152" fill="none" className="relative z-10" aria-hidden="true">
          <defs>
            <filter id="charm-clover-blur" x="-80%" y="-80%" width="260%" height="260%">
              <feGaussianBlur stdDeviation="4.5" />
            </filter>
          </defs>

          {/* Pulsating glow layer — matches line art, blurred */}
          <g
            className="charm-clover-glow-layer"
            transform="translate(0,-6)"
            filter="url(#charm-clover-blur)"
            stroke="var(--color-clover-neon, #22c55e)"
            strokeWidth="7"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d={petal} />
            <path d={petal} transform="rotate(90)" />
            <path d={petal} transform="rotate(270)" />
            <path d={bottomLobeAndStem} />
          </g>

          {/* Crisp line art on top */}
          <g
            transform="translate(0,-6)"
            stroke="var(--color-clover-neon, #22c55e)"
            strokeWidth="4"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d={petal} />
            <path d={petal} transform="rotate(90)" />
            <path d={petal} transform="rotate(270)" />
            <path d={bottomLobeAndStem} />
          </g>
        </svg>
      </div>

      {showWordmark && (
        <div className="flex flex-col items-center mt-4 text-center">
          <span className="font-display text-3xl font-bold tracking-[0.25em] text-[var(--text-primary)] ml-[0.25em] transition-colors duration-400">
            CHARM
          </span>

        </div>
      )}
    </div>
  );
}
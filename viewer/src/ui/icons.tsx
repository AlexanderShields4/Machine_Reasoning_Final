/** Hand-drawn 20px control icons. */
const Svg = ({ children }: { children: React.ReactNode }) => (
  <svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" className="icon">
    {children}
  </svg>
);

export const IconStart = () => <Svg><path d="M4.5 4h2.2v12H4.5zM15.5 4.5 8 10l7.5 5.5z" /></Svg>;
export const IconBack = () => <Svg><path d="M13.5 4.5 6 10l7.5 5.5z" /></Svg>;
export const IconForward = () => <Svg><path d="M6.5 4.5 14 10l-7.5 5.5z" /></Svg>;
export const IconEnd = () => <Svg><path d="M13.3 4h2.2v12h-2.2zM4.5 4.5 12 10l-7.5 5.5z" /></Svg>;
export const IconPlay = () => <Svg><path d="M6 3.5 16 10 6 16.5z" /></Svg>;
export const IconPause = () => <Svg><path d="M5.5 4h3v12h-3zM11.5 4h3v12h-3z" /></Svg>;
export const IconTheme = () => (
  <Svg>
    <circle cx="10" cy="10" r="6.25" className="icon-stroke" />
    <path d="M10 3.75a6.25 6.25 0 0 1 0 12.5z" />
  </Svg>
);
/** Quarter turn clockwise; the left version is its mirror image. */
export const IconRotateRight = () => (
  <Svg>
    <path className="icon-stroke" d="M10 4.25a5.75 5.75 0 1 1-5.6 4.45" />
    <path d="M9.25 1.5 13 4.25 9.25 7z" />
  </Svg>
);
export const IconRotateLeft = () => (
  <Svg>
    <g transform="matrix(-1 0 0 1 20 0)">
      <path className="icon-stroke" d="M10 4.25a5.75 5.75 0 1 1-5.6 4.45" />
      <path d="M9.25 1.5 13 4.25 9.25 7z" />
    </g>
  </Svg>
);

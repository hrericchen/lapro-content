import React from "react";
import { Composition } from "remotion";
import { CarouselSlide, type CarouselProps } from "./Carousel";
import { Reel, type ReelProps } from "./Reel";

const emptyReel: ReelProps = { fps: 30, durationInFrames: 30, segments: [] };
const demoSlide: CarouselProps = {
  header: "DEC 2026 · LAPRO · RACE LAB",
  slug: "demo",
  slide: { kind: "cta", keyword: "SPLITS", promise: "comment the word and I'll DM you the free guide", footer: ["a", "b", "c"] },
};

export const Root: React.FC = () => (
  <>
    <Composition id="CarouselSlide" component={CarouselSlide} width={1080} height={1350} fps={30} durationInFrames={1} defaultProps={demoSlide} />
    <Composition
      id="Reel"
      component={Reel}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={30}
      defaultProps={emptyReel}
      calculateMetadata={({ props }) => ({ durationInFrames: Math.max(1, props.durationInFrames), fps: props.fps })}
    />
  </>
);

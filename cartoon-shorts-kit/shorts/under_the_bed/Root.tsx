// Under the bed · the compositions Remotion can see.
import React from "react";
import { Composition } from "remotion";
import { UnderTheBedStills } from "./Scene";
import { UnderTheBedPeople } from "./People";
import { FRAMES, FPS, WIDTH, HEIGHT } from "./layout";

export const Root: React.FC = () => (
  <>
    <Composition id="UnderTheBedStills" component={UnderTheBedStills} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="UnderTheBedPeople" component={UnderTheBedPeople} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
  </>
);

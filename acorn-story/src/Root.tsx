import React from "react";
import { Composition } from "remotion";
import { AcornShort, ACORN_FRAMES } from "./acorn/Acorn";
export const Root: React.FC = () => <Composition id="AcornShort" component={AcornShort} durationInFrames={ACORN_FRAMES} fps={30} width={1920} height={1080} />;

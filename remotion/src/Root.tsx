import React from "react";
import { Composition } from "remotion";
import { TechShort, TechProps, techDefault } from "./tech/TechShort";
import { TekiProfile, TekiBanner } from "./tech/Brand";

export const Root: React.FC = () => (
  <>
    <Composition id="TechShort" component={TechShort} width={1080} height={1920} fps={30} durationInFrames={techDefault.durationInFrames}
      defaultProps={techDefault} calculateMetadata={({ props }) => ({ durationInFrames: (props as TechProps).durationInFrames })} />
    <Composition id="TekiProfile" component={TekiProfile} width={800} height={800} fps={30} durationInFrames={1} />
    <Composition id="TekiBanner" component={TekiBanner} width={2560} height={1440} fps={30} durationInFrames={1} />
  </>
);

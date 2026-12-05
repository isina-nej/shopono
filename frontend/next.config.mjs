import {prepareLabFonts} from "./scripts/prepare-lab-fonts.mjs";
prepareLabFonts();
/** @type {import('next').NextConfig} */
const config = { agentRules: false, output: "export", trailingSlash: true, poweredByHeader: false, images: { unoptimized: true } };
export default config;

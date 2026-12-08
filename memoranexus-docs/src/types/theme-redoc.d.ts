declare module '@theme/Redoc' {
  import type {ComponentType} from 'react';
  import type {RedocProps} from 'docusaurus-theme-redoc/src/types/common';
  const Redoc: ComponentType<RedocProps>;
  export default Redoc;
}

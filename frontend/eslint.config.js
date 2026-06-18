import pluginVue from 'eslint-plugin-vue'
import tseslint from 'typescript-eslint'
import prettier from '@vue/eslint-config-prettier'
import vueParser from 'vue-eslint-parser'

export default [
  {
    ignores: ['dist/**', 'node_modules/**'],
  },
  ...pluginVue.configs['flat/essential'],
  ...tseslint.configs.recommended,
  prettier,
  {
    files: ['**/*.vue', '**/*.ts'],
    languageOptions: {
      parser: vueParser,
      parserOptions: {
        parser: tseslint.parser,
      },
    },
  },
]

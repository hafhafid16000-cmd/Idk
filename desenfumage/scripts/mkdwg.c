/* mkdwg : génère un DWG R2000 propre via l'API LibreDWG à partir d'un fichier texte simple.
   Lignes (séparateur TAB) :
     Y name color lw         calque (lw en 1/100 mm, -3 = défaut)
     S layer color lw        attributs courants (color 256 = DuCalque, lw -1 = DuCalque)
     L x1 y1 x2 y2 | C x y r | A x y r a0deg a1deg | F x1 y1 .. x4 y4
     P closed n x y b ...    lwpolyline (b = bulge)
     T x y h rotdeg halign valign ax ay text   */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <dwg.h>
#include <dwg_api.h>
#define MAXL 512
static Dwg_Data *dwg; static Dwg_Object_BLOCK_HEADER *hdr;
static char *lnames[MAXL]; static BITCODE_RLL lhandles[MAXL]; static int nl = 0;
static BITCODE_RLL cur_layer = 0; static int cur_color = 256, cur_lw = -1;
static BITCODE_RLL find_layer (const char *n)
{ for (int i = 0; i < nl; i++) if (!strcmp (lnames[i], n)) return lhandles[i]; return 0; }
static void setcommon (void *ent)
{
  Dwg_Object_Entity *e = ((Dwg_Entity_LINE *)ent)->parent;
  if (cur_layer) e->layer = dwg_add_handleref (dwg, 5, cur_layer, NULL);
  e->color.index = cur_color;
  e->color.method = cur_color == 256 ? 0xc0 : (cur_color == 0 ? 0xc1 : 0xc2);
  e->linewt = dxf_revcvt_lweight (cur_lw);
}
int main (int argc, char **argv)
{
  if (argc < 3) { fprintf (stderr, "usage: mkdwg in.txt out.dwg\n"); return 1; }
  FILE *f = fopen (argv[1], "r"); if (!f) return 1;
  dwg = dwg_new_Document (R_2000, 0, 0);
  Dwg_Object *ms = dwg_model_space_object (dwg);
  hdr = ms->tio.object->tio.BLOCK_HEADER;
  dwg->header_vars.INSUNITS = 6;
  static char line[1 << 20]; long n = 0, bad = 0;
  while (fgets (line, sizeof line, f))
    {
      line[strcspn (line, "\r\n")] = 0;
      char *tok[4096]; int nt = 0; char *s = line;
      tok[nt++] = s;
      while ((s = strchr (s, '\t')) && nt < 4096) { *s++ = 0; tok[nt++] = s; }
      char c = tok[0][0]; void *ent = NULL;
      if (c == 'Y' && nt >= 4)
        {
          Dwg_Object_LAYER *lay = find_layer (tok[1]) ? NULL : dwg_add_LAYER (dwg, tok[1]);
          if (!lay) continue;
          int col = atoi (tok[2]);
          lay->color.index = col; lay->color.method = 0xc2;
          int lw = atoi (tok[3]);
          lay->linewt = dxf_revcvt_lweight (lw);
          lay->flag0 = (lay->flag0 & ~0x3e0) | ((lay->linewt & 0x1f) << 5);
          lay->on = 1; lay->plotflag = 1;
          Dwg_Object *o = dwg_obj_generic_to_object (lay, &(int){0});
          if (nl < MAXL) { lnames[nl] = strdup (tok[1]); lhandles[nl++] = o->handle.value; }
          continue;
        }
      if (c == 'S' && nt >= 4)
        { cur_layer = find_layer (tok[1]); cur_color = atoi (tok[2]); cur_lw = atoi (tok[3]); continue; }
      if (c == 'L' && nt >= 5)
        { dwg_point_3d a = { atof (tok[1]), atof (tok[2]), 0 }, b = { atof (tok[3]), atof (tok[4]), 0 };
          ent = dwg_add_LINE (hdr, &a, &b); }
      else if (c == 'C' && nt >= 4)
        { dwg_point_3d a = { atof (tok[1]), atof (tok[2]), 0 }; ent = dwg_add_CIRCLE (hdr, &a, atof (tok[3])); }
      else if (c == 'A' && nt >= 6)
        { dwg_point_3d a = { atof (tok[1]), atof (tok[2]), 0 };
          ent = dwg_add_ARC (hdr, &a, atof (tok[3]), atof (tok[4]) * M_PI / 180., atof (tok[5]) * M_PI / 180.); }
      else if (c == 'F' && nt >= 9)
        { dwg_point_3d a = { atof (tok[1]), atof (tok[2]), 0 };
          dwg_point_2d b = { atof (tok[3]), atof (tok[4]) }, d = { atof (tok[5]), atof (tok[6]) }, e = { atof (tok[7]), atof (tok[8]) };
          ent = dwg_add_SOLID (hdr, &a, &b, &d, &e); }
      else if (c == 'P' && nt >= 3)
        {
          int closed = atoi (tok[1]), np = atoi (tok[2]);
          if (np < 2 || nt < 3 + 3 * np) { bad++; continue; }
          dwg_point_2d *pts = malloc (sizeof (dwg_point_2d) * np); double *bl = malloc (sizeof (double) * np); int hasb = 0;
          for (int i = 0; i < np; i++)
            { pts[i].x = atof (tok[3 + 3 * i]); pts[i].y = atof (tok[4 + 3 * i]); bl[i] = atof (tok[5 + 3 * i]); if (bl[i] != 0) hasb = 1; }
          Dwg_Entity_LWPOLYLINE *pl = dwg_add_LWPOLYLINE (hdr, np, pts);
          if (pl)
            {
              if (closed) pl->flag |= 512;
              if (hasb) { pl->num_bulges = np; pl->bulges = (BITCODE_BD *)bl; pl->flag |= 16; bl = NULL; }
            }
          free (pts); free (bl); ent = pl;
        }
      else if (c == 'T' && nt >= 10)
        {
          dwg_point_3d a = { atof (tok[1]), atof (tok[2]), 0 };
          Dwg_Entity_TEXT *t = dwg_add_TEXT (hdr, tok[9], &a, atof (tok[3]));
          if (t)
            {
              t->rotation = atof (tok[4]) * M_PI / 180.;
              t->horiz_alignment = atoi (tok[5]); t->vert_alignment = atoi (tok[6]);
              if (t->horiz_alignment || t->vert_alignment)
                { t->alignment_pt.x = atof (tok[7]); t->alignment_pt.y = atof (tok[8]); }
            }
          ent = t;
        }
      else continue;
      if (ent) { setcommon (ent); n++; } else bad++;
    }
  fclose (f);
  int err = dwg_write_file (argv[2], dwg);
  fprintf (stderr, "entities=%ld bad=%ld layers=%d write_err=0x%x\n", n, bad, nl, err);
  return err >= DWG_ERR_CRITICAL;
}
